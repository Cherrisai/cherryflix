# CherryFlix — AI-Powered OTT Movie Recommendation System

> Hybrid ML Recommendations · Real Movie Data (TMDB) · FastAPI + Streamlit

---

huggingface deploy:https://huggingface.co/spaces/cherrisai/movies_recommendation

## 📁 Project Structure

```
cherryflix/
├── generate_dataset.py      # Step 1 — fetch real movie data from TMDB API
├── model_training.ipynb     # Step 2 — train recommendation model
├── backend.py               # Step 3 — FastAPI REST API
├── app.py                   # Step 4 — Streamlit Netflix-clone UI
├── requirements.txt         # Python dependencies
├── data/                    # Auto-generated after Step 1
│   ├── movies.csv
│   ├── users.csv
│   ├── ratings.csv
│   └── reviews.csv
└── model/                   # Auto-generated after Step 2
    └── model.pkl
```

---

## ⚙️ Setup

### 1. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Get a TMDB API Key (FREE)

1. Go to https://www.themoviedb.org/signup and create a free account
2. Go to **Settings → API** and request an API key (instant approval)
3. Open `generate_dataset.py` and replace:
   ```python
   TMDB_API_KEY = "YOUR_TMDB_API_KEY"
   ```

---

##  Running the Project (4 Steps)

### Step 1 — Generate Dataset

```bash
python generate_dataset.py
```

This fetches real movie metadata, posters, cast & crew from TMDB.
Generates: `data/movies.csv`, `data/users.csv`, `data/ratings.csv`, `data/reviews.csv`

⏱ Takes ~3–5 minutes (API rate limiting built-in)

---

### Step 2 — Train the Model

```bash
jupyter notebook model_training.ipynb
```

Or run all cells headlessly:
```bash
pip install jupyter nbconvert
jupyter nbconvert --to notebook --execute model_training.ipynb
```

Generates: `model/model.pkl` (~50–100 MB)

The model trains:
- **SVD Collaborative Filtering** (scikit-surprise)
- **TF-IDF Content-Based Filtering** (genres, actors, directors)
- **Hybrid Recommender** (60% CF + 40% CB)

---

### Step 3 — Start the FastAPI Backend

```bash
uvicorn backend:app --reload --port 8000
```

API docs available at: http://localhost:8000/docs

#### Available Endpoints:

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/login/{user_id}` | Get user profile |
| GET | `/movies` | Paginated movie list |
| GET | `/search?query=` | Search by title/actor/director |
| GET | `/filter?genre=&language=&industry=` | Filter movies |
| GET | `/trending` | Top movies by popularity |
| GET | `/top-rated` | Top movies by rating |
| GET | `/recommend/{user_id}` | Hybrid recommendations |
| GET | `/similar/{movie_id}` | Content-based similar movies |
| POST | `/like` | Like a movie |
| POST | `/dislike` | Dislike a movie |
| GET | `/movie/{movie_id}` | Full movie detail with reviews |
| GET | `/health` | System health check |

---

### Step 4 — Launch the Streamlit Frontend

```bash
streamlit run app.py
```

Opens at: http://localhost:8501

---

##  UI Features

- **CherryFlix dark theme** — deep black + cherry red
- **Hero Banner** — auto-rotates trending movies with TMDB posters
- **Horizontal scroll rows** — Trending, Top Rated, Recommendations, by genre & industry
- **Real-time search** — titles, actors, directors
- **Filters** — genre, language, industry
-  **Like/Dislike** — improves recommendations in-session
-  **Responsive layout** — works on all screen sizes

---

##  Recommendation System Architecture

```
User Request
     │
     ▼
┌─────────────────────────────────────────┐
│            Hybrid Recommender           │
│                                         │
│  ┌─────────────────┐  ┌──────────────┐  │
│  │  Collaborative  │  │   Content    │  │
│  │  Filtering      │  │   Based      │  │
│  │  (SVD - 60%)    │  │  (TF-IDF 40%)│  │
│  └────────┬────────┘  └──────┬───────┘  │
│           │                  │          │
│           └──────┬───────────┘          │
│                  │                      │
│           Weighted Blend                │
│           + MinMax Normalize            │
└─────────────────────────────────────────┘
                   │
                   ▼
            Top-N Results
```

### Collaborative Filtering (SVD)
- Matrix factorization on user-movie rating matrix
- Learns latent user preferences and movie features
- RMSE typically ~1.2–1.8 on 1–10 scale

### Content-Based Filtering (TF-IDF)
- Builds "soup" from genres, actors, directors, language, industry
- Cosine similarity between all movie pairs
- Genre weighted 3× for stronger topic matching

### Hybrid Model
- Normalizes both scores to [0, 1] range
- Final score = 0.6 × CF + 0.4 × CB
- Falls back to popularity if model not loaded

---

##  Dataset Details

| File | Rows | Description |
|------|------|-------------|
| movies.csv | ~140 | Real movies from TMDB across 7 industries |
| users.csv | 200 | Synthetic users with genre/language preferences |
| ratings.csv | 4000–10000 | Preference-weighted ratings (1–10) |
| reviews.csv | ~3000 | Short reviews with positive/neutral/negative sentiment |

### Industries Covered
- **Hollywood** — Inception, Interstellar, Godfather, etc.
- **Marvel** — Iron Man, Avengers, Spider-Man, etc.
- **DC** — Batman, Superman, Wonder Woman, etc.
- **Disney** — Frozen, Toy Story, Lion King, etc.
- **Bollywood** — DDLJ, 3 Idiots, Dangal, Pathaan, etc.
- **Tollywood** — Baahubali, RRR, Pushpa, Arjun Reddy, etc.
- **Kollywood** — Enthiran, Vikram, Beast, Master, etc.

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|------------|
| Data | TMDB API, Pandas, NumPy |
| ML Model | scikit-surprise (SVD), scikit-learn (TF-IDF) |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| Fonts | Google Fonts (Bebas Neue + Inter) |

---

## 🔧 Troubleshooting

**Backend not reachable from Streamlit?**
Make sure FastAPI is running on port 8000 before launching Streamlit.

**model.pkl not found?**
Run the Jupyter notebook (Step 2) first. Without it, the app falls back to popularity-based recommendations.

**TMDB API errors?**
Check your API key in `generate_dataset.py`. The free tier allows 40 requests/10 seconds.

**Slow recommendations?**
The hybrid model computes cosine similarity live. For production, pre-compute and cache the top-N recommendations per user.

---

## 📜 License
 Movie data © TMDB.
 ## Author by Saivignesh
