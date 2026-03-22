"""
CherryFlix — Netflix-Clone  |  streamlit run app.py
"""
import streamlit as st
import streamlit.components.v1 as components
import requests
import random
import json

API      = "http://localhost:8000"
OMDB_KEY = "68b7b72b"

st.set_page_config(page_title="CherryFlix", page_icon="C", layout="wide",
                   initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@300;400;500;600;700&display=swap');
*, *::before, *::after { box-sizing:border-box; }
html, body, [class*="css"] { font-family:'Inter',sans-serif; background:#0d0d0d; color:#e8e8e8; overflow-x:hidden; }
.stApp { background:#0d0d0d; }
#MainMenu, footer, header { visibility:hidden; }
.block-container { padding:0 !important; max-width:100% !important; }
section[data-testid="stSidebar"] { display:none; }
.stNumberInput button { display:none !important; }
.wrap { max-width:1280px; margin:0 auto; padding:0 48px; }
@media(max-width:900px) { .wrap { padding:0 28px; } }
@media(max-width:540px) { .wrap { padding:0 16px; } }
.cf-nav { position:sticky; top:0; z-index:1000; height:56px; background:rgba(8,8,8,0.97); backdrop-filter:blur(16px); border-bottom:1px solid #161616; }
.cf-nav-inner { max-width:1280px; margin:0 auto; height:56px; display:flex; align-items:center; gap:16px; padding:0 48px; }
@media(max-width:900px) { .cf-nav-inner { padding:0 28px; gap:10px; } }
.cf-logo { font-family:'Bebas Neue',sans-serif; font-size:1.85rem; color:#e50914; letter-spacing:5px; white-space:nowrap; flex-shrink:0; text-shadow:0 0 18px rgba(229,9,20,0.4); line-height:1; }
.uid-pill { font-size:0.64rem; color:#444; text-align:center; margin-top:1px; }
.hero-wrap { position:relative; width:100%; height:clamp(300px,66vh,640px); overflow:hidden; display:flex; align-items:flex-end; }
.hero-bg { position:absolute; inset:0; background-size:cover; background-position:center 20%; filter:brightness(0.34) saturate(1.2); transition:filter 0.5s; }
.hero-wrap:hover .hero-bg { filter:brightness(0.42) saturate(1.25); }
.hero-grad { position:absolute; inset:0; background: linear-gradient(to right,rgba(13,13,13,0.96) 0%,rgba(13,13,13,0.15) 60%,transparent 100%), linear-gradient(to top,rgba(13,13,13,1) 0%,transparent 55%); }
.hero-body { position:relative; z-index:2; width:100%; max-width:1280px; margin:0 auto; padding:0 48px clamp(24px,5vh,52px); }
.hero-inner { max-width:490px; }
.hero-badge { display:inline-block; background:#e50914; color:#fff; font-size:0.56rem; font-weight:700; letter-spacing:3px; text-transform:uppercase; padding:3px 10px; border-radius:2px; margin-bottom:11px; }
.hero-title { font-family:'Bebas Neue',sans-serif; font-size:clamp(1.9rem,5vw,4.4rem); line-height:1; color:#fff; margin-bottom:9px; text-shadow:2px 4px 18px rgba(0,0,0,0.9); letter-spacing:2px; }
.hero-meta { display:flex; gap:12px; align-items:center; flex-wrap:wrap; font-size:0.8rem; color:#aaa; margin-bottom:9px; }
.hero-star { color:#f5c518; font-weight:700; }
.hero-desc { font-size:0.86rem; color:#ccc; line-height:1.65; margin-bottom:18px; display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; }
.hero-btns { display:flex; gap:10px; flex-wrap:wrap; }
.hbtn { display:inline-flex; align-items:center; gap:7px; padding:9px 24px; border:none; border-radius:4px; font-size:0.87rem; font-weight:700; cursor:pointer; transition:all 0.2s; }
.hbtn-play { background:#fff; color:#000; }
.hbtn-play:hover { background:rgba(255,255,255,0.82); }
.hbtn-more { background:rgba(108,108,110,0.65); color:#fff; border:1px solid rgba(255,255,255,0.15); backdrop-filter:blur(4px); }
.hbtn-more:hover { background:rgba(108,108,110,0.45); }
.hero-det-btn { margin-top:10px; }
.hero-det-btn .stButton > button { background:rgba(108,108,110,0.65) !important; border:1px solid rgba(255,255,255,0.15) !important; color:#fff !important; font-size:0.87rem !important; font-weight:700 !important; padding:9px 24px !important; border-radius:4px !important; width:auto !important; backdrop-filter:blur(4px) !important; }
.hero-det-btn .stButton > button:hover { background:rgba(108,108,110,0.42) !important; transform:none !important; box-shadow:none !important; }
.sec-hdr { font-family:'Bebas Neue',sans-serif; font-size:clamp(1.05rem,1.9vw,1.42rem); color:#e8e8e8; letter-spacing:2px; margin:28px 0 8px; display:block; }
.sec-hdr span { color:#e50914; }
.stTextInput input { background:#141414 !important; border:1px solid #222 !important; color:#e8e8e8 !important; border-radius:6px !important; font-size:0.86rem !important; padding:8px 14px !important; height:36px !important; }
.stTextInput input:focus { border-color:#e50914 !important; box-shadow:0 0 0 2px rgba(229,9,20,0.14) !important; outline:none !important; }
.stTextInput input::placeholder { color:#333 !important; }
.stNumberInput input { background:#141414 !important; border:1px solid #222 !important; color:#e8e8e8 !important; border-radius:6px !important; font-size:0.84rem !important; height:36px !important; }
.stSelectbox > div > div { background:#141414 !important; border:1px solid #222 !important; color:#e8e8e8 !important; border-radius:6px !important; font-size:0.83rem !important; }
label { color:#383838 !important; font-size:0.68rem !important; }
p { color:#777 !important; font-size:0.79rem !important; }
.stExpander { border:1px solid #181818 !important; background:#0a0a0a !important; border-radius:8px !important; }
.stButton > button { background:#181818 !important; border:1px solid #242424 !important; color:#999 !important; border-radius:5px !important; font-size:0.77rem !important; font-weight:600 !important; padding:7px 18px !important; transition:all 0.18s !important; cursor:pointer !important; width:auto !important; }
.stButton > button:hover { background:#e50914 !important; color:#fff !important; border-color:#e50914 !important; box-shadow:0 4px 12px rgba(229,9,20,0.25) !important; transform:translateY(-1px) !important; }
.like-btn .stButton > button { background:#0a1e0c !important; border-color:#2a6e2e !important; color:#7ac47e !important; }
.like-btn .stButton > button:hover { background:#2a6e2e !important; color:#fff !important; border-color:#4caf50 !important; }
.pass-btn .stButton > button { background:#180808 !important; border-color:#6e1a1a !important; color:#de7070 !important; }
.pass-btn .stButton > button:hover { background:#b71c1c !important; color:#fff !important; border-color:#e53935 !important; }
.info-btn .stButton > button { background:#0a0e1a !important; border-color:#1a3060 !important; color:#6090d0 !important; }
.info-btn .stButton > button:hover { background:#1565c0 !important; color:#fff !important; border-color:#1976d2 !important; }
.uc { background:linear-gradient(135deg,#0b0b1c,#091320); border:1px solid #161e2c; border-radius:10px; padding:13px 16px; font-size:0.79rem; color:#666; }
.uc-name { color:#e50914; font-family:'Bebas Neue',sans-serif; font-size:1.1rem; letter-spacing:1px; margin-bottom:6px; }
.uc-row { display:flex; gap:6px; align-items:baseline; margin-bottom:2px; }
.uc-lbl { color:#282828; font-size:0.6rem; text-transform:uppercase; letter-spacing:1.5px; flex-shrink:0; min-width:68px; }
.uc-val { color:#666; font-size:0.78rem; }
.cf-div { height:1px; background:linear-gradient(to right,transparent,#181818,transparent); margin:8px 0; }
.user-bar { height:38px; display:flex; align-items:center; border-bottom:1px solid #101010; background:#090909; }
.user-bar-inner { max-width:1280px; margin:0 auto; padding:0 48px; display:flex; align-items:center; gap:10px; font-size:0.73rem; color:#333; width:100%; }
@media(max-width:900px) { .user-bar-inner { padding:0 28px; } }
.ubar-dot { width:5px; height:5px; border-radius:50%; background:#e50914; flex-shrink:0; }
.ubar-name { color:#666; font-weight:500; }
.ubar-age { color:#2e2e2e; }
.det-hero { position:relative; width:100%; height:clamp(240px,52vh,490px); overflow:hidden; display:flex; align-items:flex-end; }
.det-body { max-width:1280px; margin:0 auto; padding:20px 48px 0; }
@media(max-width:768px) { .det-body { padding:16px 28px 0; } }
.det-badge { display:inline-block; background:#e50914; color:#fff; font-size:0.55rem; font-weight:700; letter-spacing:3px; text-transform:uppercase; padding:3px 10px; border-radius:2px; margin-bottom:9px; }
.det-title { font-family:'Bebas Neue',sans-serif; font-size:clamp(1.8rem,4.2vw,3.4rem); color:#fff; letter-spacing:2px; line-height:1; margin-bottom:7px; }
.det-meta { display:flex; gap:12px; flex-wrap:wrap; font-size:0.79rem; color:#777; }
.det-star { color:#f5c518; font-weight:700; }
.det-overview { font-size:0.88rem; color:#aaa; line-height:1.75; max-width:720px; margin:16px 0 14px; }
.det-grid { display:grid; grid-template-columns:1fr 1fr; gap:12px; max-width:540px; margin-bottom:16px; }
@media(max-width:560px) { .det-grid { grid-template-columns:1fr; } }
.det-lbl { font-size:0.6rem; color:#303030; text-transform:uppercase; letter-spacing:1.5px; margin-bottom:3px; }
.det-val { font-size:0.85rem; color:#aaa; line-height:1.5; }
.rv-card { background:#0c0c0c; border:1px solid #161616; border-radius:8px; padding:11px 15px; margin-bottom:9px; max-width:760px; }
.rv-user { font-size:0.7rem; color:#303030; margin-bottom:4px; display:flex; align-items:center; gap:7px; }
.rv-text { font-size:0.84rem; color:#999; line-height:1.6; }
.rv-pos { color:#5cb85c; font-weight:700; font-size:0.59rem; background:rgba(76,175,80,0.09); padding:2px 7px; border-radius:9px; }
.rv-neu { color:#666; font-weight:700; font-size:0.59rem; background:rgba(100,100,100,0.09); padding:2px 7px; border-radius:9px; }
.rv-neg { color:#d9534f; font-weight:700; font-size:0.59rem; background:rgba(220,53,47,0.09); padding:2px 7px; border-radius:9px; }
.cf-foot { text-align:center; padding:34px 16px; color:#181818; font-size:0.66rem; border-top:1px solid #0e0e0e; margin-top:52px; letter-spacing:1.5px; }
.cf-foot span { color:#e50914; }
/* ── Card action buttons ── */
.like-btn .stButton>button {
    background:#0d1f0f !important; border:1px solid #2e6b30 !important;
    color:#6dbf72 !important; border-radius:4px !important;
    font-size:0.75rem !important; font-weight:700 !important;
    padding:4px 2px !important; width:100% !important;
    transition:all 0.15s cubic-bezier(.4,0,.2,1) !important;
}
.like-btn .stButton>button:hover {
    background:#2e7d32 !important; color:#fff !important;
    border-color:#4caf50 !important;
    transform:scale(1.06) translateY(-1px) !important;
    box-shadow:0 4px 12px rgba(46,125,50,0.45) !important;
}
.like-btn .stButton>button:active { transform:scale(0.94) !important; }
.pass-btn .stButton>button {
    background:#1a0909 !important; border:1px solid #6b2020 !important;
    color:#c97070 !important; border-radius:4px !important;
    font-size:0.75rem !important; font-weight:700 !important;
    padding:4px 2px !important; width:100% !important;
    transition:all 0.15s cubic-bezier(.4,0,.2,1) !important;
}
.pass-btn .stButton>button:hover {
    background:#c62828 !important; color:#fff !important;
    border-color:#e53935 !important;
    transform:scale(1.06) translateY(-1px) !important;
    box-shadow:0 4px 12px rgba(183,28,28,0.45) !important;
}
.pass-btn .stButton>button:active { transform:scale(0.94) !important; }
.info-btn .stButton>button {
    background:#090e1a !important; border:1px solid #1e3a6a !important;
    color:#6090d0 !important; border-radius:4px !important;
    font-size:0.75rem !important; font-weight:700 !important;
    padding:4px 2px !important; width:100% !important;
    transition:all 0.15s cubic-bezier(.4,0,.2,1) !important;
}
.info-btn .stButton>button:hover {
    background:#1565c0 !important; color:#fff !important;
    border-color:#1976d2 !important;
    transform:scale(1.06) translateY(-1px) !important;
    box-shadow:0 4px 12px rgba(21,101,192,0.45) !important;
}
.info-btn .stButton>button:active { transform:scale(0.94) !important; }
</style>
""", unsafe_allow_html=True)


# API HELPERS
@st.cache_data(ttl=120)
def api_cached(ep, ps=""):
    params = dict(p.split("=",1) for p in ps.split("&") if "=" in p) if ps else None
    try:
        r = requests.get(f"{API}{ep}", params=params, timeout=8)
        r.raise_for_status(); return r.json()
    except: return None

def api_get(ep, params=None):
    if any(ep.startswith(x) for x in ["/movie/","/login/"]):
        try:
            r = requests.get(f"{API}{ep}", params=params, timeout=8)
            r.raise_for_status(); return r.json()
        except: return None
    ps = "&".join(f"{k}={v}" for k,v in sorted((params or {}).items()))
    return api_cached(ep, ps)

def api_post(ep, payload):
    try: return requests.post(f"{API}{ep}", json=payload, timeout=6).json()
    except: return None

@st.cache_data(ttl=86400)
def fetch_poster(imdb_id, title):
    try:
        url = (f"http://www.omdbapi.com/?i={imdb_id}&apikey={OMDB_KEY}"
               if imdb_id and str(imdb_id).startswith("tt")
               else f"http://www.omdbapi.com/?t={requests.utils.quote(str(title))}&apikey={OMDB_KEY}")
        p = requests.get(url, timeout=5).json().get("Poster","")
        if p and p != "N/A": return p
    except: pass
    return None

def purl(m):
    t,i,s = m.get("title",""),m.get("imdb_id",""),m.get("poster_url","")
    r = fetch_poster(i,t)
    if r: return r
    if s and s.startswith("http") and "placeholder" not in s and "placehold" not in s: return s
    return "https://placehold.co/300x450/141414/e50914?text="+str(t).replace(" ","+")[:16]

def frat(r):
    try: return f"{float(r):.1f}"
    except: return "N/A"

def fgen(g):
    if not g: return ""
    return " · ".join(str(g).split("|")[:3])

_k = [0]
def K(): _k[0]+=1; return _k[0]

# SESSION STATE
for key,val in [("user_id",1),("liked",set()),("disliked",set()),("sel_movie",None)]:
    if key not in st.session_state: st.session_state[key]=val
_k[0]=0

# postMessage listener — components.html executes JS (st.markdown strips scripts)
components.html("""<script>
window.addEventListener('message', function(e) {
    var d = e.data;
    if (d && d.type === 'CF_ACTION') {
        var url = new URL(window.parent.location.href);
        url.searchParams.set('cf_mid', String(d.mid));
        url.searchParams.set('cf_act', d.act);
        window.parent.location.href = url.toString();
    }
});
</script>""", height=0, scrolling=False)

try:
    qp     = st.query_params
    cf_mid = int(qp.get("cf_mid", 0))
    cf_act = qp.get("cf_act", "")
    if cf_mid and cf_act:
        u = st.session_state.user_id
        if cf_act == "like":
            api_post("/like",    {"user_id": u, "movie_id": cf_mid})
            st.session_state.liked.add(cf_mid)
            st.session_state.disliked.discard(cf_mid)
        elif cf_act == "pass":
            api_post("/dislike", {"user_id": u, "movie_id": cf_mid})
            st.session_state.disliked.add(cf_mid)
            st.session_state.liked.discard(cf_mid)
        elif cf_act == "info":
            mv = api_get(f"/movie/{cf_mid}")
            if mv and isinstance(mv, dict):
                st.session_state.sel_movie = mv
        st.query_params.clear()
        st.rerun()
except: pass



# MOVIE ROW — horizontal scroll cards + native Streamlit buttons below
def movie_row(movies, uid, label="", accent="", limit=14):
    if not movies: return
    movies = movies[:limit]

    if label:
        acc = f' <span>{accent}</span>' if accent else ""
        st.markdown(f'<div class="wrap"><div class="sec-hdr">{label}{acc}</div></div>',
                    unsafe_allow_html=True)

    liked_ids    = list(st.session_state.liked)
    disliked_ids = list(st.session_state.disliked)

    # ── HTML horizontal scroll (visual only) ──
    cards_html = ""
    for m in movies:
        mid   = int(m.get("movie_id", 0))
        title = m.get("title", "?")
        rat   = frat(m.get("rating") or m.get("rating_avg") or m.get("hybrid_score"))
        gen   = fgen(m.get("genres", ""))
        img   = purl(m)
        short = (title[:14] + "\u2026") if len(title) > 14 else title
        sq    = requests.utils.quote(title[:13])
        lc    = "cf-liked"    if mid in liked_ids    else ""
        dc    = "cf-disliked" if mid in disliked_ids else ""
        cls   = f"mc {lc} {dc}".strip()
        cards_html += f"""
<div class="{cls}" id="mc{mid}">
  <img src="{img}" loading="lazy"
    onerror="this.src='https://placehold.co/300x450/141414/e50914?text={sq}'">
  <div class="badge-like">&#10084;</div>
  <div class="mc-info">
    <div class="mc-title" title="{title}">{short}</div>
    <div class="mc-rat">&#9733; {rat}</div>
    <div class="mc-gen">{gen}</div>
  </div>
</div>"""

    scroll_html = f"""
<style>
*{{box-sizing:border-box;margin:0;padding:0;}}
body{{background:transparent;overflow-x:hidden;}}
.hscroll{{display:flex;gap:12px;overflow-x:auto;overflow-y:visible;
  padding:6px 48px 8px;scroll-snap-type:x mandatory;scroll-padding-left:48px;
  scrollbar-width:thin;scrollbar-color:#1e1e1e transparent;-webkit-overflow-scrolling:touch;}}
.hscroll::-webkit-scrollbar{{height:3px;}}
.hscroll::-webkit-scrollbar-thumb{{background:#1e1e1e;border-radius:2px;}}
.mc{{flex:0 0 148px;scroll-snap-align:start;border-radius:7px 7px 0 0;
  background:#141414;position:relative;
  transition:transform 0.26s cubic-bezier(.4,0,.2,1),box-shadow 0.26s,opacity 0.28s;overflow:visible;}}
.mc:hover{{transform:scale(1.12) translateY(-8px);box-shadow:0 18px 40px rgba(0,0,0,0.85);z-index:50;}}
.mc.cf-disliked{{opacity:0.25;filter:grayscale(0.4);transform:none!important;}}
.mc.cf-liked{{outline:2px solid rgba(229,9,20,0.55);outline-offset:1px;}}
.mc img{{width:148px;height:222px;object-fit:cover;display:block;border-radius:7px 7px 0 0;pointer-events:none;}}
.badge-like{{display:none;position:absolute;top:5px;right:5px;width:22px;height:22px;
  border-radius:50%;background:rgba(229,9,20,0.95);color:#fff;
  align-items:center;justify-content:center;font-size:0.7rem;z-index:20;}}
.mc.cf-liked .badge-like{{display:flex;}}
.mc-info{{padding:6px 8px 6px;background:#141414;border-radius:0 0 5px 5px;}}
.mc-title{{font-size:0.69rem;font-weight:600;color:#ccc;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}}
.mc-rat{{font-size:0.58rem;color:#f5c518;margin-top:2px;}}
.mc-gen{{font-size:0.55rem;color:#444;margin-top:1px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}}
</style>
<div class="hscroll">{cards_html}</div>"""

    components.html(scroll_html, height=310, scrolling=False)

    # ── Native Streamlit buttons aligned under each card ──
    st.markdown('<div class="wrap">', unsafe_allow_html=True)
    cols = st.columns(len(movies))
    for col, m in zip(cols, movies):
        mid   = int(m.get("movie_id", 0))
        title = m.get("title", "?")
        wid   = K()
        with col:
            b1, b2, b3 = st.columns([1,1,1])
            with b1:
                st.markdown('<div class="like-btn">', unsafe_allow_html=True)
                if st.button("\u2665", key=f"l{wid}", help="Like"):
                    api_post("/like", {"user_id": uid, "movie_id": mid})
                    st.session_state.liked.add(mid)
                    st.session_state.disliked.discard(mid)
                    st.toast(f"Liked {title[:14]}!")
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
            with b2:
                st.markdown('<div class="pass-btn">', unsafe_allow_html=True)
                if st.button("\u2715", key=f"p{wid}", help="Pass"):
                    api_post("/dislike", {"user_id": uid, "movie_id": mid})
                    st.session_state.disliked.add(mid)
                    st.session_state.liked.discard(mid)
                    st.toast(f"Passed {title[:14]}")
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
            with b3:
                st.markdown('<div class="info-btn">', unsafe_allow_html=True)
                if st.button("\u24d8", key=f"i{wid}", help="Info"):
                    full = api_get(f"/movie/{mid}")
                    st.session_state.sel_movie = full if full and isinstance(full, dict) else m
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
# MOVIE DETAIL PAGE
def show_detail(movie):
    mid      = movie.get("movie_id",0)
    title    = movie.get("title","Unknown")
    img      = purl(movie)
    rating   = frat(movie.get("rating") or movie.get("rating_avg") or 0)
    year     = movie.get("year") or movie.get("release_year","")
    genres   = fgen(movie.get("genres",""))
    director = movie.get("director","N/A")
    cast     = str(movie.get("cast","")).replace("|",", ")
    industry = movie.get("industry","")
    language = movie.get("language","")
    runtime  = movie.get("runtime","")
    overview = movie.get("overview","No description available.")
    imdb_id  = movie.get("imdb_id","")

    st.markdown('<div class="det-body" style="padding-top:14px;padding-bottom:4px">', unsafe_allow_html=True)
    if st.button("Back to Home", key="back_home"):
        st.session_state.sel_movie = None
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    rt = f"<span>{runtime} min</span>" if runtime else ""
    st.markdown(f"""
<div class="det-hero">
  <div class="hero-bg" style="background-image:url('{img}')"></div>
  <div class="hero-grad"></div>
  <div class="hero-body">
    <div class="hero-inner" style="max-width:560px">
      <div class="det-badge">{industry}  ·  {language}</div>
      <div class="det-title">{title}</div>
      <div class="det-meta">
        <span class="det-star">&#9733; {rating}</span>
        <span>{year}</span>
        <span>{genres}</span>
        {rt}
      </div>
    </div>
  </div>
</div>""", unsafe_allow_html=True)

    st.markdown(f"""
<div class="det-body">
  <div class="det-overview">{overview}</div>
  <div class="det-grid">
    <div><div class="det-lbl">Director</div><div class="det-val">{director}</div></div>
    <div><div class="det-lbl">Cast</div><div class="det-val">{cast}</div></div>
  </div>
</div>""", unsafe_allow_html=True)

    st.markdown('<div class="det-body" style="padding-top:0;padding-bottom:18px">', unsafe_allow_html=True)
    ba, bb, bc, _ = st.columns([1,1,2,4])
    with ba:
        st.markdown('<div class="like-btn">', unsafe_allow_html=True)
        if st.button("Like", key=f"dl{mid}"):
            api_post("/like", {"user_id":st.session_state.user_id,"movie_id":mid})
            st.session_state.liked.add(mid)
            st.toast(f"Liked {title[:18]}!")
        st.markdown('</div>', unsafe_allow_html=True)
    with bb:
        st.markdown('<div class="pass-btn">', unsafe_allow_html=True)
        if st.button("Dislike", key=f"dd{mid}"):
            api_post("/dislike", {"user_id":st.session_state.user_id,"movie_id":mid})
            st.session_state.disliked.add(mid)
            st.toast(f"Disliked {title[:18]}")
        st.markdown('</div>', unsafe_allow_html=True)
    with bc:
        if imdb_id:
            st.markdown(
                f'<a href="https://www.imdb.com/title/{imdb_id}" target="_blank" '+
                f'style="display:inline-flex;align-items:center;gap:6px;margin-top:4px;'+
                f'padding:7px 18px;border:1px solid #966000;border-radius:5px;'+
                f'color:#f5c518;font-size:0.76rem;font-weight:600;text-decoration:none;'+
                f'background:rgba(245,197,24,0.06)">&#9733; IMDb</a>',
                unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="det-body">', unsafe_allow_html=True)
    st.markdown('<div class="sec-hdr">User <span>Reviews</span></div>', unsafe_allow_html=True)
    rd = api_get(f"/movie/{mid}")
    reviews = rd.get("reviews",[]) if rd and isinstance(rd,dict) else []
    if reviews:
        rv_html = ""
        for rv in reviews[:8]:
            sent = rv.get("sentiment","neutral")
            sc = {"positive":"rv-pos","neutral":"rv-neu","negative":"rv-neg"}.get(sent,"rv-neu")
            rv_html += (f'<div class="rv-card"><div class="rv-user">User {rv.get("user_id","")} '+
                        f'<span class="{sc}">{sent.upper()}</span></div>'+
                        f'<div class="rv-text">{rv.get("review","")}</div></div>')
        st.markdown(rv_html, unsafe_allow_html=True)
    else:
        st.markdown('<p style="color:#222;font-size:0.8rem">No reviews yet.</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    sim = api_get(f"/similar/{mid}",{"n":"10"})
    sim_list = sim if isinstance(sim,list) else []
    if sim_list:
        movie_row(sim_list, st.session_state.user_id, "Similar", "Movies")

# DETAIL PAGE GUARD
if st.session_state.get("sel_movie"):
    st.markdown('<div class="cf-nav"><div class="cf-nav-inner"><div class="cf-logo">CHERRYFLIX</div></div></div>', unsafe_allow_html=True)
    show_detail(st.session_state.sel_movie)
    st.markdown('<div class="cf-foot"><span>CherryFlix</span>  ·  AI-Powered Movie Recommendations</div>', unsafe_allow_html=True)
    st.stop()

# NAVBAR
st.markdown('<div class="cf-nav"><div class="cf-nav-inner">', unsafe_allow_html=True)
nc1, nc2, nc3 = st.columns([1.5, 5, 1.2])
with nc1:
    st.markdown('<div class="cf-logo">CHERRYFLIX</div>', unsafe_allow_html=True)
with nc2:
    search_input = st.text_input("", placeholder="Search title, actor, language, industry...", label_visibility="collapsed", key="search_box")
with nc3:
    uid = st.number_input("", min_value=1, max_value=200, value=st.session_state.user_id, label_visibility="collapsed", key="uid_box", help="User ID 1-200")
    st.session_state.user_id = int(uid)
    st.markdown(f'<div class="uid-pill">User {int(uid)}</div>', unsafe_allow_html=True)
st.markdown('</div></div>', unsafe_allow_html=True)

# USER INFO
user_data = api_get(f"/login/{int(uid)}")
if user_data:
    name = user_data.get("name", f"User {uid}")
    age  = user_data.get("age","")
    gp   = user_data.get("preferred_genres","").replace("|","  ·  ")
    lp   = user_data.get("preferred_langs","").replace("|","  ·  ")
    ip   = user_data.get("preferred_industry","")
    st.markdown(f"""
<div class="user-bar">
  <div class="user-bar-inner">
    <div class="ubar-dot"></div>
    <span class="ubar-name">{name}</span>
    <span class="ubar-age">·  Age {age}</span>
  </div>
</div>""", unsafe_allow_html=True)
else:
    name,age,gp,lp,ip = f"User {uid}","","","",""

st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
st.markdown('<div class="wrap">', unsafe_allow_html=True)

if user_data:
    with st.expander(f"Preferences  ·  {name}", expanded=False):
        st.markdown(f"""<div class="uc">
  <div class="uc-name">{name}</div>
  <div class="uc-row"><span class="uc-lbl">Age</span><span class="uc-val">{age}</span></div>
  <div class="uc-row"><span class="uc-lbl">Genres</span><span class="uc-val">{gp}</span></div>
  <div class="uc-row"><span class="uc-lbl">Languages</span><span class="uc-val">{lp}</span></div>
  <div class="uc-row"><span class="uc-lbl">Industry</span><span class="uc-val">{ip}</span></div>
</div>""", unsafe_allow_html=True)
    st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)

fc1, fc2, fc3 = st.columns(3)
with fc1:
    sel_genre = st.selectbox("Genre", ["All","Action","Drama","Comedy","Thriller","Sci-Fi","Romance","Horror","Crime","Superhero","Animation","Biography","Musical","Fantasy","Sport"])
with fc2:
    sel_lang  = st.selectbox("Language", ["All","English","Hindi","Tamil","Telugu","Korean"])
with fc3:
    sel_ind   = st.selectbox("Industry", ["All","Hollywood","Bollywood","Tollywood","Kollywood","Marvel","DC","Disney"])

st.markdown('<div class="cf-div" style="margin:10px 0 0"></div></div>', unsafe_allow_html=True)

# SEARCH
if search_input.strip():
    q = search_input.strip()
    st.markdown(f'<div class="wrap"><div class="sec-hdr">Results for <span>"{q}"</span></div></div>', unsafe_allow_html=True)
    hits   = (api_get("/search",{"query":q}) or {}).get("results",[])
    l_hits = (api_get("/filter",{"language":q}) or {}).get("results",[])
    i_hits = (api_get("/filter",{"industry":q}) or {}).get("results",[])
    seen, all_hits = set(), []
    for m in hits+l_hits+i_hits:
        mid = m.get("movie_id")
        if mid not in seen: seen.add(mid); all_hits.append(m)
    if all_hits:
        movie_row(all_hits[:18], int(uid))
    else:
        st.markdown('<div class="wrap"><p style="color:#333;padding:12px 0">No results found.</p></div>', unsafe_allow_html=True)
    st.stop()

# FILTER
if sel_genre != "All" or sel_lang != "All" or sel_ind != "All":
    params = {}
    if sel_genre != "All": params["genre"]    = sel_genre
    if sel_lang  != "All": params["language"] = sel_lang
    if sel_ind   != "All": params["industry"] = sel_ind
    label = " · ".join(v for v in [sel_genre,sel_lang,sel_ind] if v!="All")
    hits  = (api_get("/filter",params) or {}).get("results",[])
    movie_row(hits, int(uid), "Filtered", label)
    st.stop()

# HOME HERO
trending_raw = api_get("/trending",{"limit":"20"})
trending = trending_raw if isinstance(trending_raw,list) else []

if trending:
    hero  = random.choice(trending[:8])
    hi    = purl(hero)
    ht    = hero.get("title","CherryFlix Pick")
    hd    = str(hero.get("overview",""))[:260]
    hr    = frat(hero.get("rating") or hero.get("rating_avg"))
    hy    = hero.get("year") or hero.get("release_year","")
    hg    = fgen(hero.get("genres",""))
    hind  = hero.get("industry","")
    st.markdown(f"""
<div class="hero-wrap">
  <div class="hero-bg" style="background-image:url('{hi}')"></div>
  <div class="hero-grad"></div>
  <div class="hero-body">
    <div class="hero-inner">
      <div class="hero-badge">{hind}  ·  Trending</div>
      <div class="hero-title">{ht}</div>
      <div class="hero-meta">
        <span class="hero-star">&#9733; {hr}</span>
        <span>{hy}</span>
        <span>{hg}</span>
      </div>
      <div class="hero-desc">{hd}</div>
      <div class="hero-btns">
        <button class="hbtn hbtn-play">&#9654; Play</button>
        <button class="hbtn hbtn-more">&#9432; More Info</button>
      </div>
    </div>
  </div>
</div>""", unsafe_allow_html=True)
    st.markdown('<div class="hero-det-btn"><div class="wrap">', unsafe_allow_html=True)
    if st.button(f"Open Details — {ht[:30]}", key="hero_open"):
        st.session_state.sel_movie = hero
        st.rerun()
    st.markdown('</div></div>', unsafe_allow_html=True)

st.markdown('<div style="height:4px"></div>', unsafe_allow_html=True)

# HOME ROWS — Recommended first, then liked, then trending, then categories
recs = api_get(f"/recommend/{int(uid)}",{"n":"16"})
movie_row((recs if isinstance(recs,list) else [])[:12], int(uid), "Recommended", "For You")

if st.session_state.liked:
    last = list(st.session_state.liked)[-1]
    sim  = api_get(f"/similar/{last}",{"n":"12"})
    movie_row((sim if isinstance(sim,list) else [])[:12], int(uid), "Because You", "Liked It")

movie_row(trending[:12], int(uid), "Trending", "Now")

top = api_get("/top-rated",{"limit":"16"})
movie_row((top if isinstance(top,list) else [])[:12], int(uid), "Top", "Rated")

if user_data:
    for g in [x.strip() for x in user_data.get("preferred_genres","").split("|") if x.strip()][:3]:
        gm = (api_get("/filter",{"genre":g}) or {}).get("results",[])
        movie_row(gm[:12], int(uid), "Because You Like", g)
    for lang in [x.strip() for x in user_data.get("preferred_langs","").split("|") if x.strip()][:2]:
        if lang.lower()=="english": continue
        lm = (api_get("/filter",{"language":lang}) or {}).get("results",[])
        movie_row(lm[:12], int(uid), "Top Rated in", lang)
    ind = user_data.get("preferred_industry","").strip()
    if ind:
        im = (api_get("/filter",{"industry":ind}) or {}).get("results",[])
        movie_row(im[:12], int(uid), "Your Favourite", ind)

for g,sfx in [("Action","Picks"),("Comedy","Picks"),("Romance","Films"),("Thriller","Films"),("Sci-Fi","Films"),("Horror","Films"),("Biography","Films"),("Drama","Films")]:
    gm = (api_get("/filter",{"genre":g}) or {}).get("results",[])
    movie_row(gm[:12], int(uid), g, sfx)

for ind,sfx in [("Marvel","Universe"),("DC","Universe"),("Disney","Classics"),("Bollywood","Hits"),("Tollywood","Hits"),("Kollywood","Hits"),("Hollywood","Classics")]:
    im = (api_get("/filter",{"industry":ind}) or {}).get("results",[])
    movie_row(im[:12], int(uid), ind, sfx)

st.markdown('<div class="cf-foot"><span>CherryFlix</span>  ·  AI-Powered Movie Recommendations  ·  FastAPI + Streamlit</div>', unsafe_allow_html=True)
