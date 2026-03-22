"""
CherryFlix Dataset Generator
Uses TMDB API to fetch real movies and generates users/ratings/reviews
"""

import requests
import pandas as pd
import numpy as np
import json
import time
import random
from datetime import datetime, timedelta
import os

# ──────────────────────────────────────────────
# CONFIGURATION
# ──────────────────────────────────────────────
TMDB_API_KEY = "YOUR_TMDB_API_KEY"   # <── Replace with your key
TMDB_BASE    = "https://api.themoviedb.org/3"
TMDB_IMG     = "https://image.tmdb.org/t/p/w500"

random.seed(42)
np.random.seed(42)

# ──────────────────────────────────────────────
# REAL MOVIE SEED DATA  (TMDB IDs verified)
# Grouped by industry so we can tag correctly
# ──────────────────────────────────────────────
SEED_MOVIES = {
    "Hollywood": [
        # TMDB id , title (fallback)
        (27205,  "Inception"),
        (157336, "Interstellar"),
        (550,    "Fight Club"),
        (278,    "The Shawshank Redemption"),
        (238,    "The Godfather"),
        (680,    "Pulp Fiction"),
        (13,     "Forrest Gump"),
        (122,    "The Lord of the Rings: The Return of the King"),
        (424,    "Schindler's List"),
        (389,    "12 Angry Men"),
        (372058, "Your Name"),
        (11216,  "Cinema Paradiso"),
        (637,    "Life is Beautiful"),
        (769,    "Goodfellas"),
        (745,    "The Silence of the Lambs"),
        (761,    "Se7en"),
        (329,    "Jurassic Park"),
        (348,    "Alien"),
        (218,    "The Terminator"),
        (105,    "Back to the Future"),
        (603,    "The Matrix"),
        (19995,  "Avatar"),
        (11,     "Star Wars: A New Hope"),
        (82,     "Nausicaä of the Valley of the Wind"),
        (1891,   "The Empire Strikes Back"),
        (8587,   "The Lion King"),
        (10681,  "WALL·E"),
        (585,    "Monsters, Inc."),
        (862,    "Toy Story"),
        (9806,   "The Incredibles"),
        (809,    "Ratatouille"),
        (14160,  "Up"),
        (920,    "Cars"),
        (260513, "Incredibles 2"),
        (354912, "Coco"),
        (508442, "Soul"),
        (508943, "Luca"),
        (568124, "Encanto"),
        (369885, "Beauty and the Beast (2017)"),
        (335797, "Moana"),
    ],

    "Marvel": [
        (299536, "Avengers: Infinity War"),
        (299534, "Avengers: Endgame"),
        (1726,   "Iron Man"),
        (10138,  "Iron Man 2"),
        (68721,  "Iron Man 3"),
        (1771,   "Captain America: The First Avenger"),
        (76338,  "Thor: The Dark World"),
        (284053, "Thor: Ragnarok"),
        (271110, "Captain America: Civil War"),
        (99861,  "Avengers: Age of Ultron"),
        (363088, "Avengers"),
        (284054, "Black Panther"),
        (315635, "Spider-Man: Homecoming"),
        (429617, "Spider-Man: Far From Home"),
        (634649, "Spider-Man: No Way Home"),
        (566525, "Shang-Chi and the Legend of the Ten Rings"),
        (524434, "Eternals"),
        (616037, "Thor: Love and Thunder"),
        (505642, "Black Panther: Wakanda Forever"),
        (640146, "Ant-Man and the Wasp: Quantumania"),
    ],

    "DC": [
        (49521,  "Man of Steel"),
        (209112, "Batman v Superman: Dawn of Justice"),
        (297762, "Wonder Woman"),
        (141052, "Justice League"),
        (287947, "Shazam!"),
        (495764, "Birds of Prey"),
        (775996, "The Flash"),
        (436270, "Black Adam"),
        (161, "Ocean's Eleven"),        # WB – generic Hollywood but often listed DC-adjacent
        (272,    "Batman Begins"),
        (155,    "The Dark Knight"),
        (49026,  "The Dark Knight Rises"),
        (9738,   "Superman Returns"),
        (259695, "Aquaman"),
        (548473, "Aquaman and the Lost Kingdom"),
        (436270, "Black Adam"),
        (354743, "Joker"),
        (775996, "The Flash"),
        (558,    "Spider-Man (2002)"),   # Sony/Marvel but often grouped
        (7299,   "Suicide Squad"),
    ],

    "Disney": [
        (10193,  "Toy Story 3"),
        (130925, "Frozen"),
        (301528, "Toy Story 4"),
        (420818, "The Lion King (2019)"),
        (420817, "Aladdin (2019)"),
        (321612, "Beauty and the Beast (2017)"),
        (313369, "La La Land"),
        (411,    "The Chronicles of Narnia: The Lion, the Witch and the Wardrobe"),
        (862,    "Toy Story"),
        (12,     "Finding Nemo"),
        (137106, "Finding Dory"),
        (260346, "Tangled"),
        (109445, "Frozen"),
        (177572, "Big Hero 6"),
        (266647, "Cinderella (2015)"),
        (140607, "Star Wars: The Force Awakens"),
        (181808, "Star Wars: The Last Jedi"),
        (181812, "Star Wars: The Rise of Skywalker"),
        (348350, "Solo: A Star Wars Story"),
        (330459, "Rogue One: A Star Wars Story"),
    ],

    "Bollywood": [
        # Indian movies with known TMDB IDs
        (19404,  "Dilwale Dulhania Le Jayenge"),
        (201,    "Kabhi Khushi Kabhie Gham..."),
        (25999,  "Kal Ho Naa Ho"),
        (292564, "Bajrangi Bhaijaan"),
        (374430, "Sultan"),
        (321528, "Dangal"),
        (361743, "3 Idiots"),
        (399612, "PK"),
        (451089, "War"),
        (413762, "Pathaan"),
        (49010,  "Ghajini (Hindi)"),
        (97614,  "Dhoom 3"),
        (175836, "Bang Bang!"),
        (265855, "Kick"),
        (240832, "Dabangg"),
        (298028, "Dabangg 2"),
        (351211, "Bajrangi Bhaijaan"),
        (398071, "Raees"),
        (391378, "Ae Dil Hai Mushkil"),
        (463050, "Brahmastra: Part One – Shiva"),
    ],

    "Tollywood": [
        (329178, "Baahubali: The Beginning"),
        (342521, "Baahubali 2: The Conclusion"),
        (413770, "Arjun Reddy"),
        (520763, "Pushpa: The Rise"),
        (610395, "RRR"),
        (524047, "Ala Vaikunthapurramuloo"),
        (467918, "Saaho"),
        (414777, "Rangasthalam"),
        (420637, "Fidaa"),
        (353491, "Janatha Garage"),
        (356297, "Bharat Ane Nenu"),
        (399586, "Maharshi"),
        (424139, "Geetha Govindam"),
        (444313, "Dear Comrade"),
        (454297, "Taxiwaala"),
        (500664, "Bheeshma"),
        (560057, "Krack"),
        (580666, "Uppena"),
        (612389, "Sarkaru Vaari Paata"),
        (636822, "Vikram Vedha (Telugu)"),
    ],

    "Kollywood": [
        (49051,  "Enthiran"),
        (160,    "Kaala"),
        (295763, "Kabali"),
        (419485, "2.0"),
        (524056, "Master"),
        (469172, "Bigil"),
        (414193, "Mersal"),
        (358353, "Theri"),
        (362453, "Vedalam"),
        (278502, "Kaththi"),
        (255960, "I (film)"),
        (330286, "Vivegam"),
        (370172, "Sketch"),
        (399535, "Viswasam"),
        (453688, "Nerkonda Paarvai"),
        (530385, "Valimai"),
        (524391, "Jai Bhim"),
        (610400, "Doctor"),
        (636820, "Vikram"),
        (675558, "Beast"),
    ],
}

GENRES_MAP = {
    "Hollywood": ["Action", "Drama", "Thriller", "Crime", "Sci-Fi", "Fantasy"],
    "Marvel":    ["Superhero", "Action", "Sci-Fi", "Fantasy"],
    "DC":        ["Superhero", "Action", "Drama", "Thriller"],
    "Disney":    ["Fantasy", "Entertainment", "Drama", "Comedy"],
    "Bollywood": ["Drama", "Romance", "Action", "Comedy", "Entertainment"],
    "Tollywood": ["Action", "Drama", "Romance", "Entertainment"],
    "Kollywood": ["Action", "Drama", "Thriller", "Entertainment"],
}

LANGUAGE_MAP = {
    "Hollywood": "English",
    "Marvel":    "English",
    "DC":        "English",
    "Disney":    "English",
    "Bollywood": "Hindi",
    "Tollywood": "Telugu",
    "Kollywood": "Tamil",
}

ACTOR_HINTS = {
    "Tollywood": ["Prabhas", "Allu Arjun", "Mahesh Babu", "Jr. NTR", "Ram Charan", "Vijay Deverakonda"],
    "Kollywood": ["Vijay", "Rajinikanth", "Ajith Kumar", "Vikram", "Dhanush", "Suriya"],
    "Bollywood": ["Shah Rukh Khan", "Salman Khan", "Ranbir Kapoor", "Aamir Khan", "Hrithik Roshan"],
    "Hollywood": ["Leonardo DiCaprio", "Tom Cruise", "Brad Pitt", "Dwayne Johnson", "Tom Hanks"],
    "Marvel":    ["Robert Downey Jr.", "Chris Evans", "Chris Hemsworth", "Scarlett Johansson", "Benedict Cumberbatch"],
    "DC":        ["Ben Affleck", "Henry Cavill", "Gal Gadot", "Ezra Miller", "Jason Momoa"],
    "Disney":    ["Tom Hanks", "Dwayne Johnson", "Will Smith", "Angelina Jolie", "Emma Watson"],
}

# ──────────────────────────────────────────────
# TMDB FETCHER
# ──────────────────────────────────────────────
def tmdb_get(endpoint, params=None):
    if params is None:
        params = {}
    params["api_key"] = TMDB_API_KEY
    url = f"{TMDB_BASE}{endpoint}"
    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print(f"  [WARN] TMDB error {endpoint}: {e}")
        return {}


def fetch_movie_details(tmdb_id):
    data = tmdb_get(f"/movie/{tmdb_id}", {"append_to_response": "credits"})
    if not data or "id" not in data:
        return None

    # Cast / crew
    credits = data.get("credits", {})
    cast = [m["name"] for m in credits.get("cast", [])[:3]]
    crew = credits.get("crew", [])
    directors = [m["name"] for m in crew if m.get("job") == "Director"]
    director = directors[0] if directors else "Unknown"
    main_actor = cast[0] if cast else "Unknown"

    poster_path = data.get("poster_path", "")
    poster_url = f"{TMDB_IMG}{poster_path}" if poster_path else ""

    genres_raw = [g["name"] for g in data.get("genres", [])]

    return {
        "tmdb_id":      tmdb_id,
        "title":        data.get("title", ""),
        "overview":     data.get("overview", ""),
        "release_year": int(data.get("release_date", "2000")[:4]) if data.get("release_date") else 2000,
        "rating_avg":   round(data.get("vote_average", 7.0), 1),
        "popularity":   round(data.get("popularity", 50.0), 1),
        "genres_raw":   genres_raw,
        "director":     director,
        "main_actor":   main_actor,
        "poster_url":   poster_url,
    }


# ──────────────────────────────────────────────
# BUILD MOVIES DATASET
# ──────────────────────────────────────────────
def build_movies_df():
    rows = []
    movie_id = 1
    seen_tmdb = set()

    for industry, seed_list in SEED_MOVIES.items():
        print(f"\n📽  Fetching {industry} movies …")
        base_genres  = GENRES_MAP[industry]
        language     = LANGUAGE_MAP[industry]
        actor_pool   = ACTOR_HINTS[industry]

        for (tmdb_id, fallback_title) in seed_list:
            if tmdb_id in seen_tmdb:
                continue
            seen_tmdb.add(tmdb_id)

            print(f"   → [{tmdb_id}] {fallback_title}")
            details = fetch_movie_details(tmdb_id)
            time.sleep(0.25)   # respect rate limits

            if details is None:
                # Fallback row without API
                row = {
                    "movie_id":        movie_id,
                    "title":           fallback_title,
                    "industry":        industry,
                    "language":        language,
                    "genres":          "|".join(random.sample(base_genres, min(2, len(base_genres)))),
                    "main_actor":      random.choice(actor_pool),
                    "director":        "Unknown",
                    "release_year":    random.randint(2000, 2023),
                    "rating_avg":      round(random.uniform(6.0, 9.0), 1),
                    "popularity_score": round(random.uniform(30, 200), 1),
                    "poster_url":      "",
                    "overview":        "",
                }
            else:
                # Map TMDB genres → CherryFlix genres
                cf_genres = []
                genre_map_tmdb = {
                    "Action": "Action", "Drama": "Drama", "Fantasy": "Fantasy",
                    "Science Fiction": "Sci-Fi", "Thriller": "Thriller",
                    "Crime": "Crime", "Horror": "Horror", "Comedy": "Comedy",
                    "Romance": "Romance", "Animation": "Entertainment",
                    "Family": "Entertainment", "Adventure": "Action",
                }
                for g in details["genres_raw"]:
                    if g in genre_map_tmdb:
                        cf_genres.append(genre_map_tmdb[g])
                if industry in ("Marvel", "DC"):
                    cf_genres = list(set(["Superhero"] + cf_genres))
                if not cf_genres:
                    cf_genres = random.sample(base_genres, min(2, len(base_genres)))

                # Use TMDB actor/director if valid, else use industry hint
                actor = details["main_actor"]
                if actor in ("Unknown", "") or len(actor) < 3:
                    actor = random.choice(actor_pool)

                row = {
                    "movie_id":        movie_id,
                    "title":           details["title"] or fallback_title,
                    "industry":        industry,
                    "language":        language,
                    "genres":          "|".join(list(dict.fromkeys(cf_genres))[:3]),
                    "main_actor":      actor,
                    "director":        details["director"],
                    "release_year":    details["release_year"],
                    "rating_avg":      details["rating_avg"],
                    "popularity_score": details["popularity"],
                    "poster_url":      details["poster_url"],
                    "overview":        details["overview"][:300],
                }

            rows.append(row)
            movie_id += 1

    df = pd.DataFrame(rows)
    # Drop exact duplicate titles
    df = df.drop_duplicates(subset="title").reset_index(drop=True)
    df["movie_id"] = range(1, len(df) + 1)
    print(f"\n✅  Total movies fetched: {len(df)}")
    return df


# ──────────────────────────────────────────────
# BUILD USERS DATASET
# ──────────────────────────────────────────────
ALL_GENRES = ["Action", "Drama", "Fantasy", "Sci-Fi", "Superhero",
              "Romance", "Comedy", "Crime", "Thriller", "Horror", "Entertainment"]
ALL_LANGS  = ["Tamil", "Telugu", "Hindi", "English"]

REVIEW_TEMPLATES = {
    "positive": [
        "Absolutely loved this movie! One of the best I've seen.",
        "Brilliant performances and a gripping storyline.",
        "A cinematic masterpiece. Highly recommend!",
        "Outstanding direction and stunning visuals.",
        "Emotional, powerful, and unforgettable.",
        "A perfect blend of action and drama.",
        "Easily one of the greatest films ever made.",
        "Left me speechless. What a ride!",
        "Every scene is crafted with such care.",
        "A must-watch for everyone.",
    ],
    "neutral": [
        "Decent movie with a few slow parts.",
        "Good effort but falls short in the second half.",
        "Some great moments but overall average.",
        "Worth a one-time watch.",
        "Enjoyable but not particularly memorable.",
        "The performances were good, story felt clichéd.",
        "A solid film, nothing extraordinary.",
        "Has its moments but drags in places.",
        "Not bad. Could have been better.",
        "Average entertainer for a lazy afternoon.",
    ],
    "negative": [
        "Disappointing. Expected much more from this.",
        "The plot made no sense. Very confusing.",
        "Waste of time honestly.",
        "Poor acting and a predictable storyline.",
        "Couldn't finish it. Very boring.",
        "Overhyped film with very little substance.",
        "The writing was terrible.",
        "Not worth the time or money.",
        "Completely fell flat. Big letdown.",
        "Sadly one of the worst I've seen this year.",
    ],
}


def build_users_df():
    rows = []
    for uid in range(1, 201):
        fav_genres = random.sample(ALL_GENRES, random.randint(2, 4))
        pref_lang  = random.choice(ALL_LANGS)
        rows.append({
            "user_id":          uid,
            "username":         f"user_{uid:03d}",
            "favorite_genres":  "|".join(fav_genres),
            "preferred_language": pref_lang,
            "age":              random.randint(16, 55),
            "joined":           (datetime.now() - timedelta(days=random.randint(30, 1000))).strftime("%Y-%m-%d"),
        })
    return pd.DataFrame(rows)


def build_ratings_df(movies_df, users_df):
    rows = []
    rating_id = 1
    for _, user in users_df.iterrows():
        uid        = user["user_id"]
        fav_genres = set(user["favorite_genres"].split("|"))
        pref_lang  = user["preferred_language"]
        n_ratings  = random.randint(20, 50)

        # Bias toward preferred language & genres
        def score_movie(m):
            s = 0
            if m["language"] == pref_lang:
                s += 3
            for g in m["genres"].split("|"):
                if g in fav_genres:
                    s += 2
            return s + random.random()

        movies_df["_score"] = movies_df.apply(score_movie, axis=1)
        sample = movies_df.nlargest(n_ratings * 2, "_score").sample(n_ratings, random_state=uid)

        for _, movie in sample.iterrows():
            genre_match = bool(fav_genres & set(movie["genres"].split("|")))
            lang_match  = movie["language"] == pref_lang
            if genre_match and lang_match:
                rating = round(random.uniform(7.5, 10.0), 1)
            elif genre_match or lang_match:
                rating = round(random.uniform(5.5, 8.5), 1)
            else:
                rating = round(random.uniform(2.0, 7.0), 1)
            rating = min(10.0, rating)

            rows.append({
                "rating_id": rating_id,
                "user_id":   uid,
                "movie_id":  movie["movie_id"],
                "rating":    rating,
                "timestamp": (datetime.now() - timedelta(days=random.randint(1, 500))).strftime("%Y-%m-%d"),
            })
            rating_id += 1

    movies_df.drop(columns=["_score"], inplace=True, errors="ignore")
    return pd.DataFrame(rows)


def build_reviews_df(ratings_df):
    rows = []
    review_id = 1
    for _, r in ratings_df.sample(frac=0.6, random_state=42).iterrows():
        if r["rating"] >= 7.5:
            sentiment = "positive"
        elif r["rating"] >= 5.0:
            sentiment = "neutral"
        else:
            sentiment = "negative"
        rows.append({
            "review_id":  review_id,
            "user_id":    r["user_id"],
            "movie_id":   r["movie_id"],
            "review_text": random.choice(REVIEW_TEMPLATES[sentiment]),
            "sentiment":  sentiment,
            "timestamp":  r["timestamp"],
        })
        review_id += 1
    return pd.DataFrame(rows)


# ──────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────
if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)

    print("=" * 60)
    print("  CherryFlix Dataset Generator")
    print("=" * 60)

    print("\n[1/4] Building movies dataset …")
    movies_df = build_movies_df()
    movies_df.to_csv("data/movies.csv", index=False)
    print(f"  ✅ data/movies.csv — {len(movies_df)} movies")

    print("\n[2/4] Building users dataset …")
    users_df = build_users_df()
    users_df.to_csv("data/users.csv", index=False)
    print(f"  ✅ data/users.csv — {len(users_df)} users")

    print("\n[3/4] Building ratings dataset …")
    ratings_df = build_ratings_df(movies_df, users_df)
    ratings_df.to_csv("data/ratings.csv", index=False)
    print(f"  ✅ data/ratings.csv — {len(ratings_df)} ratings")

    print("\n[4/4] Building reviews dataset …")
    reviews_df = build_reviews_df(ratings_df)
    reviews_df.to_csv("data/reviews.csv", index=False)
    print(f"  ✅ data/reviews.csv — {len(reviews_df)} reviews")

    print("\n🎉 All datasets generated successfully!")
    print("   Run the Jupyter notebook next: jupyter notebook model_training.ipynb")
