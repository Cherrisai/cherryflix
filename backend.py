"""
CherryFlix FastAPI Backend
Run: uvicorn backend:app --reload --port 8000
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import pandas as pd
import numpy as np
import joblib
import os

# ──────────────────────────────────────────────
# APP SETUP
# ──────────────────────────────────────────────
app = FastAPI(title="CherryFlix API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ──────────────────────────────────────────────
# LOAD DATA & MODEL
# ──────────────────────────────────────────────
DATA_DIR  = "data"
MODEL_PATH = "model/model.pkl"

movies_df  = pd.read_csv(f"{DATA_DIR}/movies.csv")
users_df   = pd.read_csv(f"{DATA_DIR}/users.csv")
ratings_df = pd.read_csv(f"{DATA_DIR}/ratings.csv")
reviews_df = pd.read_csv(f"{DATA_DIR}/reviews.csv")

# Likes / dislikes (in-memory store; swap for DB in production)
likes_store    = {}   # {user_id: set(movie_ids)}
dislikes_store = {}   # {user_id: set(movie_ids)}

# Load ML model bundle
model_bundle = None
if os.path.exists(MODEL_PATH):
    model_bundle = joblib.load(MODEL_PATH)
    svd_model    = model_bundle["svd"]        # surprise SVD or sklearn TruncatedSVD
    content_sim  = model_bundle["content_sim"]
    movies_df    = model_bundle["movies_df"]  # enriched copy from notebook
    ratings_df   = model_bundle["ratings_df"]
    print(f"✅ Model loaded  |  backend: {'surprise' if model_bundle.get('use_surprise', True) else 'sklearn'}")
else:
    print("⚠️  model.pkl not found — recommendation endpoints will fall back to popularity")


# ──────────────────────────────────────────────
# HELPERS
# ──────────────────────────────────────────────
def df_to_records(df: pd.DataFrame) -> list:
    return df.replace({np.nan: None}).to_dict(orient="records")


def get_movie_index(movie_id: int) -> Optional[int]:
    idxs = movies_df.index[movies_df["movie_id"] == movie_id].tolist()
    return idxs[0] if idxs else None


def hybrid_recommend_for_user(user_id: int, n: int = 20) -> pd.DataFrame:
    """Return top-n hybrid recommendations (surprise or sklearn)."""
    if model_bundle is None:
        return movies_df.nlargest(n, "popularity")

    from sklearn.preprocessing import MinMaxScaler
    rated = set(ratings_df[ratings_df["user_id"] == user_id]["movie_id"])
    unrated = movies_df[~movies_df["movie_id"].isin(rated)].copy()
    if unrated.empty:
        return movies_df.nlargest(n, "popularity")

    use_surprise = model_bundle.get("use_surprise", True)
    if use_surprise:
        unrated["cf_score"] = unrated["movie_id"].apply(
            lambda mid: svd_model.predict(user_id, mid).est
        )
    else:
        _user_idx  = model_bundle.get("user_idx", {})
        _movie_idx = model_bundle.get("movie_idx", {})
        _R_hat     = model_bundle.get("R_hat")
        uid = _user_idx.get(user_id)
        if uid is None or _R_hat is None:
            unrated["cf_score"] = 0.0
        else:
            unrated["cf_score"] = unrated["movie_id"].apply(
                lambda mid: float(_R_hat[uid, _movie_idx[mid]]) if mid in _movie_idx else 0.0
            )

    top_rated_ids = (
        ratings_df[ratings_df["user_id"] == user_id]
        .nlargest(5, "rating")["movie_id"].tolist()
    )
    if top_rated_ids:
        top_idxs = [get_movie_index(m) for m in top_rated_ids if get_movie_index(m) is not None]
        if top_idxs:
            unrated_idxs = [get_movie_index(m) for m in unrated["movie_id"] if get_movie_index(m) is not None]
            sim_sub = content_sim[np.ix_(unrated_idxs, top_idxs)]
            unrated = unrated.copy()
            unrated.loc[:, "cb_score"] = sim_sub.mean(axis=1)
        else:
            unrated["cb_score"] = 0.0
    else:
        unrated["cb_score"] = 0.0

    scaler = MinMaxScaler()
    if unrated["cf_score"].std() > 0:
        unrated["cf_score"] = scaler.fit_transform(unrated[["cf_score"]])
    if unrated["cb_score"].std() > 0:
        unrated["cb_score"] = scaler.fit_transform(unrated[["cb_score"]])

    unrated["hybrid_score"] = 0.6 * unrated["cf_score"] + 0.4 * unrated["cb_score"]
    return unrated.nlargest(n, "hybrid_score")


# ──────────────────────────────────────────────
# SCHEMAS
# ──────────────────────────────────────────────
class LikeRequest(BaseModel):
    user_id:  int
    movie_id: int


# ──────────────────────────────────────────────
# ROUTES
# ──────────────────────────────────────────────

@app.get("/")
def root():
    return {"app": "CherryFlix", "status": "running", "version": "1.0.0"}


@app.get("/login/{user_id}")
def login(user_id: int):
    user = users_df[users_df["user_id"] == user_id]
    if user.empty:
        raise HTTPException(status_code=404, detail="User not found")
    return df_to_records(user)[0]


@app.get("/movies")
def get_movies(
    page: int = Query(1, ge=1),
    per_page: int = Query(40, le=100),
):
    start = (page - 1) * per_page
    end   = start + per_page
    subset = movies_df.iloc[start:end]
    return {
        "total":   len(movies_df),
        "page":    page,
        "results": df_to_records(subset),
    }


@app.get("/search")
def search(query: str = Query(..., min_length=1)):
    mask = (
        movies_df["title"].str.contains(query, case=False, na=False)
        | movies_df["cast"].str.contains(query, case=False, na=False)
        | movies_df["director"].str.contains(query, case=False, na=False)
        | movies_df["genres"].str.contains(query, case=False, na=False)
        | movies_df["language"].str.contains(query, case=False, na=False)
        | movies_df["industry"].str.contains(query, case=False, na=False)
        | movies_df["overview"].str.contains(query, case=False, na=False)
    )
    results = movies_df[mask].head(40)
    return {"query": query, "results": df_to_records(results)}


@app.get("/filter")
def filter_movies(
    genre:    Optional[str] = None,
    language: Optional[str] = None,
    industry: Optional[str] = None,
):
    df = movies_df.copy()
    if genre:
        df = df[df["genres"].str.contains(genre, case=False, na=False)]
    if language:
        df = df[df["language"].str.lower() == language.lower()]
    if industry:
        df = df[df["industry"].str.lower() == industry.lower()]
    return {"count": len(df), "results": df_to_records(df)}


@app.get("/trending")
def trending(limit: int = Query(20, le=50)):
    top = movies_df.nlargest(limit, "popularity")
    return df_to_records(top)


@app.get("/top-rated")
def top_rated(limit: int = Query(20, le=50)):
    top = movies_df.nlargest(limit, "rating")
    return df_to_records(top)


@app.get("/recommend/{user_id}")
def recommend(user_id: int, n: int = Query(20, le=50)):
    user = users_df[users_df["user_id"] == user_id]
    if user.empty:
        raise HTTPException(status_code=404, detail="User not found")
    recs = hybrid_recommend_for_user(user_id, n=n)
    return df_to_records(recs)


@app.get("/similar/{movie_id}")
def similar(movie_id: int, n: int = Query(10, le=30)):
    idx = get_movie_index(movie_id)
    if idx is None:
        raise HTTPException(status_code=404, detail="Movie not found")

    if model_bundle is not None:
        sim_scores = list(enumerate(content_sim[idx]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:n+1]
        indices = [i[0] for i in sim_scores]
        results = movies_df.iloc[indices]
    else:
        # Fallback: same genre movies
        target_genres = set(movies_df.iloc[idx]["genres"].split("|"))
        mask = movies_df["genres"].apply(
            lambda g: bool(target_genres & set(g.split("|"))) if pd.notna(g) else False
        )
        results = movies_df[mask & (movies_df["movie_id"] != movie_id)].head(n)

    return df_to_records(results)


@app.post("/like")
def like_movie(req: LikeRequest):
    likes_store.setdefault(req.user_id, set()).add(req.movie_id)
    dislikes_store.get(req.user_id, set()).discard(req.movie_id)
    return {"status": "liked", "user_id": req.user_id, "movie_id": req.movie_id}


@app.post("/dislike")
def dislike_movie(req: LikeRequest):
    dislikes_store.setdefault(req.user_id, set()).add(req.movie_id)
    likes_store.get(req.user_id, set()).discard(req.movie_id)
    return {"status": "disliked", "user_id": req.user_id, "movie_id": req.movie_id}


@app.get("/user/{user_id}/profile")
def get_user_profile(user_id: int):
    user = users_df[users_df["user_id"] == user_id]
    if user.empty:
        raise HTTPException(status_code=404, detail="User not found")
    row = user.iloc[0]
    return {
        "user_id":          int(row["user_id"]),
        "name":             str(row.get("name", f"User_{user_id}")),
        "age":              int(row["age"]) if "age" in row else "N/A",
        "preferred_genres": str(row.get("preferred_genres", "")),
        "preferred_langs":  str(row.get("preferred_langs", "")),
        "preferred_industry": str(row.get("preferred_industry", "")),
    }


@app.get("/user/{user_id}/likes")
def get_likes(user_id: int):
    ids = likes_store.get(user_id, set())
    results = movies_df[movies_df["movie_id"].isin(ids)]
    return df_to_records(results)


@app.get("/movie/{movie_id}")
def get_movie(movie_id: int):
    movie = movies_df[movies_df["movie_id"] == movie_id]
    if movie.empty:
        raise HTTPException(status_code=404, detail="Movie not found")
    movie_data = df_to_records(movie)[0]
    # Attach reviews
    movie_reviews = reviews_df[reviews_df["movie_id"] == movie_id].head(5)
    movie_data["reviews"] = df_to_records(movie_reviews)
    return movie_data


@app.get("/genres")
def get_genres():
    all_genres = set()
    for g in movies_df["genres"].dropna():
        all_genres.update(g.split("|"))
    return sorted(all_genres)


@app.get("/industries")
def get_industries():
    return sorted(movies_df["industry"].dropna().unique().tolist())


@app.get("/health")
def health():
    return {
        "status":        "healthy",
        "movies":        len(movies_df),
        "users":         len(users_df),
        "ratings":       len(ratings_df),
        "model_loaded":  model_bundle is not None,
    }
