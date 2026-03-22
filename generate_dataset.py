"""
CherryFlix — Fast Offline Dataset Generator
Generates realistic CSVs instantly with no API calls.
"""
import os, random
import pandas as pd
import numpy as np

random.seed(42)
np.random.seed(42)
os.makedirs("data", exist_ok=True)

MOVIES_RAW = [
    # Hollywood
    ("Inception",2010,["Sci-Fi","Thriller"],"Christopher Nolan",["Leonardo DiCaprio","Joseph Gordon-Levitt"],"Hollywood","English",8.8,"tt1375666"),
    ("Interstellar",2014,["Sci-Fi","Drama"],"Christopher Nolan",["Matthew McConaughey","Anne Hathaway"],"Hollywood","English",8.6,"tt0816692"),
    ("The Dark Knight",2008,["Action","Crime","Drama"],"Christopher Nolan",["Christian Bale","Heath Ledger"],"Hollywood","English",9.0,"tt0468569"),
    ("Parasite",2019,["Drama","Thriller"],"Bong Joon-ho",["Song Kang-ho","Lee Sun-kyun"],"Hollywood","Korean",8.5,"tt6751668"),
    ("The Godfather",1972,["Crime","Drama"],"Francis Ford Coppola",["Marlon Brando","Al Pacino"],"Hollywood","English",9.2,"tt0068646"),
    ("Pulp Fiction",1994,["Crime","Drama"],"Quentin Tarantino",["John Travolta","Uma Thurman"],"Hollywood","English",8.9,"tt0110912"),
    ("The Matrix",1999,["Sci-Fi","Action"],"The Wachowskis",["Keanu Reeves","Laurence Fishburne"],"Hollywood","English",8.7,"tt0133093"),
    ("Fight Club",1999,["Drama","Thriller"],"David Fincher",["Brad Pitt","Edward Norton"],"Hollywood","English",8.8,"tt0137523"),
    ("Forrest Gump",1994,["Drama","Romance"],"Robert Zemeckis",["Tom Hanks","Robin Wright"],"Hollywood","English",8.8,"tt0109830"),
    ("Goodfellas",1990,["Crime","Drama"],"Martin Scorsese",["Ray Liotta","Robert De Niro"],"Hollywood","English",8.7,"tt0099685"),
    ("The Silence of the Lambs",1991,["Crime","Thriller"],"Jonathan Demme",["Jodie Foster","Anthony Hopkins"],"Hollywood","English",8.6,"tt0102926"),
    ("Schindler's List",1993,["Drama","History"],"Steven Spielberg",["Liam Neeson","Ben Kingsley"],"Hollywood","English",9.0,"tt0108052"),
    ("The Shawshank Redemption",1994,["Drama"],"Frank Darabont",["Tim Robbins","Morgan Freeman"],"Hollywood","English",9.3,"tt0111161"),
    ("Whiplash",2014,["Drama","Music"],"Damien Chazelle",["Miles Teller","J.K. Simmons"],"Hollywood","English",8.5,"tt2582802"),
    ("La La Land",2016,["Drama","Music","Romance"],"Damien Chazelle",["Ryan Gosling","Emma Stone"],"Hollywood","English",8.0,"tt3783958"),
    ("Get Out",2017,["Horror","Thriller"],"Jordan Peele",["Daniel Kaluuya","Allison Williams"],"Hollywood","English",7.7,"tt5052448"),
    ("Dune",2021,["Sci-Fi","Adventure"],"Denis Villeneuve",["Timothée Chalamet","Zendaya"],"Hollywood","English",8.0,"tt1160419"),
    ("Oppenheimer",2023,["Drama","History"],"Christopher Nolan",["Cillian Murphy","Emily Blunt"],"Hollywood","English",8.9,"tt15398776"),
    ("Barbie",2023,["Comedy","Fantasy"],"Greta Gerwig",["Margot Robbie","Ryan Gosling"],"Hollywood","English",6.9,"tt1517268"),
    ("The Revenant",2015,["Action","Drama"],"Alejandro G. Iñárritu",["Leonardo DiCaprio","Tom Hardy"],"Hollywood","English",8.0,"tt1663202"),
    # Marvel
    ("Iron Man",2008,["Action","Superhero"],"Jon Favreau",["Robert Downey Jr.","Gwyneth Paltrow"],"Marvel","English",7.9,"tt0371746"),
    ("The Avengers",2012,["Action","Superhero"],"Joss Whedon",["Robert Downey Jr.","Chris Evans"],"Marvel","English",8.0,"tt0848228"),
    ("Avengers: Infinity War",2018,["Action","Superhero"],"Russo Brothers",["Robert Downey Jr.","Josh Brolin"],"Marvel","English",8.4,"tt4154756"),
    ("Avengers: Endgame",2019,["Action","Superhero"],"Russo Brothers",["Robert Downey Jr.","Chris Evans"],"Marvel","English",8.4,"tt4154796"),
    ("Black Panther",2018,["Action","Superhero"],"Ryan Coogler",["Chadwick Boseman","Michael B. Jordan"],"Marvel","English",7.3,"tt1825683"),
    ("Spider-Man: No Way Home",2021,["Action","Superhero"],"Jon Watts",["Tom Holland","Zendaya"],"Marvel","English",8.2,"tt10872600"),
    ("Thor: Ragnarok",2017,["Action","Comedy","Superhero"],"Taika Waititi",["Chris Hemsworth","Tom Hiddleston"],"Marvel","English",7.9,"tt3501632"),
    ("Guardians of the Galaxy",2014,["Action","Comedy","Superhero"],"James Gunn",["Chris Pratt","Zoe Saldana"],"Marvel","English",8.0,"tt2015381"),
    ("Doctor Strange",2016,["Action","Fantasy","Superhero"],"Scott Derrickson",["Benedict Cumberbatch","Chiwetel Ejiofor"],"Marvel","English",7.5,"tt1211837"),
    ("Captain America: Civil War",2016,["Action","Superhero"],"Russo Brothers",["Chris Evans","Robert Downey Jr."],"Marvel","English",7.8,"tt3498820"),
    # DC
    ("Batman v Superman",2016,["Action","Superhero"],"Zack Snyder",["Ben Affleck","Henry Cavill"],"DC","English",6.4,"tt2975590"),
    ("Wonder Woman",2017,["Action","Superhero"],"Patty Jenkins",["Gal Gadot","Chris Pine"],"DC","English",7.4,"tt0451279"),
    ("Aquaman",2018,["Action","Superhero"],"James Wan",["Jason Momoa","Amber Heard"],"DC","English",6.9,"tt1477834"),
    ("Joker",2019,["Crime","Drama","Thriller"],"Todd Phillips",["Joaquin Phoenix","Robert De Niro"],"DC","English",8.4,"tt7286456"),
    ("The Batman",2022,["Action","Crime","Superhero"],"Matt Reeves",["Robert Pattinson","Zoë Kravitz"],"DC","English",7.8,"tt1877830"),
    ("Man of Steel",2013,["Action","Superhero"],"Zack Snyder",["Henry Cavill","Amy Adams"],"DC","English",7.0,"tt0770828"),
    ("Shazam!",2019,["Action","Comedy","Superhero"],"David F. Sandberg",["Zachary Levi","Mark Strong"],"DC","English",7.0,"tt0448115"),
    # Disney
    ("The Lion King",1994,["Animation","Drama"],"Roger Allers",["Matthew Broderick","James Earl Jones"],"Disney","English",8.5,"tt0110357"),
    ("Frozen",2013,["Animation","Musical"],"Chris Buck",["Idina Menzel","Kristen Bell"],"Disney","English",7.4,"tt2294629"),
    ("Moana",2016,["Animation","Musical"],"Ron Clements",["Auli'i Cravalho","Dwayne Johnson"],"Disney","English",7.6,"tt3521164"),
    ("Encanto",2021,["Animation","Musical"],"Jared Bush",["Stephanie Beatriz","María Cecilia Botero"],"Disney","English",7.2,"tt2953050"),
    ("Coco",2017,["Animation","Drama","Musical"],"Lee Unkrich",["Anthony Gonzalez","Gael García Bernal"],"Disney","English",8.4,"tt2380307"),
    ("Soul",2020,["Animation","Comedy","Drama"],"Pete Docter",["Jamie Foxx","Tina Fey"],"Disney","English",8.0,"tt2283336"),
    ("Ratatouille",2007,["Animation","Comedy","Drama"],"Brad Bird",["Patton Oswalt","Ian Holm"],"Disney","English",8.1,"tt0382932"),
    ("Up",2009,["Animation","Adventure","Drama"],"Pete Docter",["Edward Asner","Jordan Nagai"],"Disney","English",8.3,"tt1049413"),
    # Bollywood
    ("3 Idiots",2009,["Comedy","Drama"],"Rajkumar Hirani",["Aamir Khan","Madhavan"],"Bollywood","Hindi",8.4,"tt1187043"),
    ("Dangal",2016,["Biography","Drama","Sport"],"Nitesh Tiwari",["Aamir Khan","Fatima Sana Shaikh"],"Bollywood","Hindi",8.3,"tt5074352"),
    ("PK",2014,["Comedy","Drama"],"Rajkumar Hirani",["Aamir Khan","Anushka Sharma"],"Bollywood","Hindi",8.1,"tt3469114"),
    ("Lagaan",2001,["Drama","Sport"],"Ashutosh Gowariker",["Aamir Khan","Gracy Singh"],"Bollywood","Hindi",8.1,"tt0169102"),
    ("DDLJ",1995,["Drama","Romance"],"Aditya Chopra",["Shah Rukh Khan","Kajol"],"Bollywood","Hindi",8.1,"tt0112870"),
    ("Kabir Singh",2019,["Drama","Romance"],"Sandeep Vanga",["Shahid Kapoor","Kiara Advani"],"Bollywood","Hindi",7.1,"tt8983202"),
    ("Andhadhun",2018,["Crime","Thriller"],"Sriram Raghavan",["Ayushmann Khurrana","Tabu"],"Bollywood","Hindi",8.2,"tt8303148"),
    ("Gangs of Wasseypur",2012,["Action","Crime","Drama"],"Anurag Kashyap",["Manoj Bajpayee","Nawazuddin Siddiqui"],"Bollywood","Hindi",8.2,"tt1954470"),
    ("Zindagi Na Milegi Dobara",2011,["Adventure","Comedy","Drama"],"Zoya Akhtar",["Hrithik Roshan","Farhan Akhtar"],"Bollywood","Hindi",8.2,"tt1562872"),
    ("Dil Chahta Hai",2001,["Comedy","Drama","Romance"],"Farhan Akhtar",["Aamir Khan","Saif Ali Khan"],"Bollywood","Hindi",8.1,"tt0292490"),
    ("Queen",2014,["Drama"],"Vikas Bahl",["Kangana Ranaut","Rajkummar Rao"],"Bollywood","Hindi",8.2,"tt3322420"),
    ("Gully Boy",2019,["Drama","Music"],"Zoya Akhtar",["Ranveer Singh","Alia Bhatt"],"Bollywood","Hindi",7.9,"tt8108942"),
    ("RRR",2022,["Action","Drama"],"S.S. Rajamouli",["N.T. Rama Rao Jr.","Ram Charan"],"Bollywood","Telugu",7.9,"tt8115900"),
    # Tollywood
    ("Baahubali: The Beginning",2015,["Action","Drama"],"S.S. Rajamouli",["Prabhas","Rana Daggubati"],"Tollywood","Telugu",8.0,"tt2631186"),
    ("Baahubali 2: The Conclusion",2017,["Action","Drama"],"S.S. Rajamouli",["Prabhas","Anushka Shetty"],"Tollywood","Telugu",8.2,"tt4849438"),
    ("Arjun Reddy",2017,["Drama","Romance"],"Sandeep Vanga",["Vijay Deverakonda","Shalini Pandey"],"Tollywood","Telugu",8.1,"tt6374718"),
    ("Pushpa: The Rise",2021,["Action","Crime"],"Sukumar",["Allu Arjun","Fahadh Faasil"],"Tollywood","Telugu",7.6,"tt9691224"),
    ("Ala Vaikunthapurramuloo",2020,["Action","Comedy"],"Trivikram Srinivas",["Allu Arjun","Pooja Hegde"],"Tollywood","Telugu",7.4,"tt9900782"),
    ("Magadheera",2009,["Action","Fantasy","Romance"],"S.S. Rajamouli",["Ram Charan","Kajal Aggarwal"],"Tollywood","Telugu",7.7,"tt1369702"),
    ("Jersey",2019,["Drama","Sport"],"Gowtam Tinnanuri",["Nani","Shraddha Srinath"],"Tollywood","Telugu",8.5,"tt9286788"),
    ("Mahanati",2018,["Biography","Drama"],"Nag Ashwin",["Keerthy Suresh","Dulquer Salmaan"],"Tollywood","Telugu",8.6,"tt6688162"),
    ("Uppena",2021,["Drama","Romance"],"Buchi Babu Sana",["Panja Vaisshnav Tej","Krithi Shetty"],"Tollywood","Telugu",7.6,"tt14002388"),
    ("Kshanam",2016,["Crime","Mystery","Thriller"],"Ravikanth Perepu",["Adivi Sesh","Adah Sharma"],"Tollywood","Telugu",8.3,"tt5478478"),
    # Kollywood
    ("Vikram",2022,["Action","Thriller"],"Lokesh Kanagaraj",["Kamal Haasan","Vijay Sethupathi"],"Kollywood","Tamil",8.4,"tt10954600"),
    ("Master",2021,["Action","Thriller"],"Lokesh Kanagaraj",["Vijay","Vijay Sethupathi"],"Kollywood","Tamil",7.7,"tt9900782"),
    ("96",2018,["Drama","Romance"],"C. Prem Kumar",["Vijay Sethupathi","Trisha Krishnan"],"Kollywood","Tamil",8.5,"tt7910166"),
    ("Mersal",2017,["Action","Drama"],"Atlee",["Vijay","Kajal Aggarwal"],"Kollywood","Tamil",7.6,"tt7016936"),
    ("Super Deluxe",2019,["Comedy","Drama","Thriller"],"Thiagarajan Kumararaja",["Vijay Sethupathi","Fahadh Faasil"],"Kollywood","Tamil",8.3,"tt8108942"),
    ("Kaithi",2019,["Action","Thriller"],"Lokesh Kanagaraj",["Karthi","Narain"],"Kollywood","Tamil",8.5,"tt9900782"),
    ("Soorarai Pottru",2020,["Biography","Drama"],"Sudha Kongara",["Suriya","Aparna Balamurali"],"Kollywood","Tamil",8.7,"tt10084972"),
    ("Ponniyin Selvan: I",2022,["Action","Drama","History"],"Mani Ratnam",["Vikram","Aishwarya Rai"],"Kollywood","Tamil",7.8,"tt10954600"),
    ("Vada Chennai",2018,["Crime","Drama"],"Vetrimaaran",["Dhanush","Aishwarya Rajesh"],"Kollywood","Tamil",8.5,"tt6166392"),
    ("Pariyerum Perumal",2018,["Drama"],"Mari Selvaraj",["Kathir","Anandhi"],"Kollywood","Tamil",8.7,"tt8108942"),
]

records = []
for i, m in enumerate(MOVIES_RAW, 1):
    title, year, genres, director, cast, industry, lang, rating, imdb = m
    records.append({
        "movie_id":   i,
        "title":      title,
        "year":       year,
        "genres":     "|".join(genres),
        "director":   director,
        "cast":       "|".join(cast),
        "industry":   industry,
        "language":   lang,
        "rating":     rating,
        "votes":      random.randint(50000, 2000000),
        "overview":   (f"{title} is a {', '.join(genres)} film directed by {director}, "
                       f"starring {cast[0]}. A {lang} production from {industry} ({year})."),
        "poster_url": f"https://via.placeholder.com/300x450/1a1a2e/e50914?text={title.replace(' ', '+')}",
        "imdb_id":    imdb,
        "popularity": round(random.uniform(20, 200), 2),
        "runtime":    random.randint(90, 180),
        "budget":     random.randint(10, 300) * 1_000_000,
        "revenue":    random.randint(50, 2000) * 1_000_000,
    })

movies_df = pd.DataFrame(records)
movies_df.to_csv("data/movies.csv", index=False)
print(f"✅ movies.csv  — {len(movies_df)} movies")

GENRE_POOL = ["Action","Comedy","Drama","Sci-Fi","Thriller","Horror","Romance",
              "Superhero","Animation","Crime","Biography","Musical","Fantasy","Sport"]
LANG_POOL  = ["English","Hindi","Telugu","Tamil","Korean"]
INDUSTRIES = ["Hollywood","Marvel","DC","Disney","Bollywood","Tollywood","Kollywood"]

users = [{"user_id":uid,"name":f"User_{uid}","age":random.randint(18,55),
          "preferred_genres":"|".join(random.sample(GENRE_POOL,k=random.randint(2,4))),
          "preferred_langs":"|".join(random.sample(LANG_POOL,k=random.randint(1,3))),
          "preferred_industry":random.choice(INDUSTRIES)} for uid in range(1,201)]
users_df = pd.DataFrame(users)
users_df.to_csv("data/users.csv", index=False)
print(f"✅ users.csv   — {len(users_df)} users")

movie_ids = movies_df["movie_id"].tolist()
rating_rows, seen = [], set()
for uid in range(1, 201):
    u = users_df[users_df.user_id==uid].iloc[0]
    pref_genres = set(u.preferred_genres.split("|"))
    pref_langs  = set(u.preferred_langs.split("|"))
    for mid in random.sample(movie_ids, min(random.randint(20,50), len(movie_ids))):
        if (uid,mid) in seen: continue
        seen.add((uid,mid))
        row = movies_df[movies_df.movie_id==mid].iloc[0]
        base = 3.0
        if set(row.genres.split("|")) & pref_genres: base += random.uniform(0.5,1.5)
        if row.language in pref_langs: base += random.uniform(0.3,0.7)
        base = min(5.0, max(1.0, base + random.gauss(0,0.4)))
        rating_rows.append({"user_id":uid,"movie_id":mid,
                             "rating":round(base*2)/2,
                             "timestamp":random.randint(1_600_000_000,1_750_000_000)})

ratings_df = pd.DataFrame(rating_rows)
ratings_df.to_csv("data/ratings.csv", index=False)
print(f"✅ ratings.csv — {len(ratings_df)} ratings")

POS=["Absolutely loved it!","A masterpiece!","One of the best films ever made.","Brilliant!","Highly recommend!"]
NEU=["It was decent.","Pretty average overall.","Had its moments.","Not bad, not great.","Watchable."]
NEG=["Disappointing.","Didn't enjoy it much.","Overrated.","Not my cup of tea.","Could be better."]

reviews=[]
for _,r in ratings_df.sample(min(500,len(ratings_df))).iterrows():
    if r.rating>=4.0:   text,sent=random.choice(POS),"positive"
    elif r.rating>=3.0: text,sent=random.choice(NEU),"neutral"
    else:               text,sent=random.choice(NEG),"negative"
    reviews.append({"user_id":int(r.user_id),"movie_id":int(r.movie_id),
                    "review":text,"sentiment":sent,"timestamp":int(r.timestamp)})

pd.DataFrame(reviews).to_csv("data/reviews.csv", index=False)
print(f"✅ reviews.csv — {len(reviews)} reviews")
print("\n🎉 Dataset ready in data/ — run the notebook next!")
