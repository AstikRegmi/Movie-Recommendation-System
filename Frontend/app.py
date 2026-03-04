import requests
import streamlit as st

# =============================
# CONFIG
# =============================

# 👉 CHANGE THIS when testing locally
API_BASE = "https://movie-rec-466x.onrender.com"
# API_BASE = "http://127.0.0.1:8000"

TMDB_IMG = "https://image.tmdb.org/t/p/w500"

st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")

# =============================
# STYLES
# =============================
st.markdown(
    """
<style>
.block-container { padding-top: 1rem; padding-bottom: 2rem; max-width: 1400px; }
.small-muted { color:#6b7280; font-size: 0.92rem; }
.movie-title { font-size: 0.9rem; line-height: 1.15rem; height: 2.3rem; overflow: hidden; }
.card { border: 1px solid rgba(0,0,0,0.08); border-radius: 16px; padding: 14px; background: rgba(255,255,255,0.7); }
</style>
""",
    unsafe_allow_html=True,
)

# =============================
# SESSION STATE
# =============================
if "view" not in st.session_state:
    st.session_state.view = "home"

if "selected_tmdb_id" not in st.session_state:
    st.session_state.selected_tmdb_id = None


# =============================
# NAVIGATION
# =============================
def goto_home():
    st.session_state.view = "home"
    st.session_state.selected_tmdb_id = None
    st.rerun()


def goto_details(tmdb_id: int):
    st.session_state.view = "details"
    st.session_state.selected_tmdb_id = tmdb_id
    st.rerun()


# =============================
# API HELPER
# =============================
@st.cache_data(ttl=30)
def api_get_json(path: str, params=None):
    try:
        r = requests.get(f"{API_BASE}{path}", params=params, timeout=25)
        if r.status_code != 200:
            return None, f"HTTP {r.status_code}"
        return r.json(), None
    except Exception as e:
        return None, str(e)


# =============================
# POSTER GRID
# =============================
def poster_grid(cards, cols=6, key_prefix="grid"):
    if not cards:
        st.info("No movies to show.")
        return

    rows = (len(cards) + cols - 1) // cols
    idx = 0

    for r in range(rows):
        columns = st.columns(cols)
        for c in range(cols):
            if idx >= len(cards):
                break

            movie = cards[idx]
            idx += 1

            tmdb_id = movie.get("tmdb_id")
            title = movie.get("title", "Untitled")
            poster = movie.get("poster_url")

            with columns[c]:
                if poster:
                    st.image(poster, use_container_width=True)
                else:
                    st.write("🖼️ No poster")

                if st.button("Open", key=f"{key_prefix}_{idx}_{tmdb_id}"):
                    if tmdb_id:
                        goto_details(tmdb_id)

                st.markdown(
                    f"<div class='movie-title'>{title}</div>",
                    unsafe_allow_html=True
                )


# =============================
# SIDEBAR
# =============================
with st.sidebar:
    st.markdown("## 🎬 Menu")

    if st.button("🏠 Home"):
        goto_home()

    st.markdown("---")

    home_category = st.selectbox(
        "Home Category",
        ["trending", "popular", "top_rated", "now_playing", "upcoming"]
    )

    grid_cols = st.slider("Grid columns", 4, 8, 6)


# =============================
# HEADER
# =============================
st.title("🎬 Movie Recommender")
st.divider()


# ==========================================================
# HOME VIEW
# ==========================================================
if st.session_state.view == "home":

    search = st.text_input("Search movie title")

    st.divider()

    # SEARCH MODE
    if search.strip():

        data, err = api_get_json("/tmdb/search", {"query": search})

        if err or not data:
            st.error(f"Search failed: {err}")
        else:

            # Support both API shapes
            if isinstance(data, dict) and "results" in data:
                raw = data["results"]
                cards = []
                for m in raw:
                    if m.get("id") and m.get("title"):
                        cards.append({
                            "tmdb_id": m["id"],
                            "title": m["title"],
                            "poster_url": f"{TMDB_IMG}{m['poster_path']}" if m.get("poster_path") else None
                        })
            elif isinstance(data, list):
                cards = data
            else:
                cards = []

            st.markdown("### Results")
            poster_grid(cards[:24], cols=grid_cols, key_prefix="search")

        st.stop()

    # HOME FEED MODE
    st.markdown(f"### 🏠 {home_category.replace('_',' ').title()}")

    home_cards, err = api_get_json("/home", {"category": home_category, "limit": 24})

    if err or not home_cards:
        st.error(f"Home feed failed: {err}")
    else:
        poster_grid(home_cards, cols=grid_cols, key_prefix="home")


# ==========================================================
# DETAILS VIEW
# ==========================================================
elif st.session_state.view == "details":

    tmdb_id = st.session_state.selected_tmdb_id

    if not tmdb_id:
        st.warning("No movie selected.")
        if st.button("Back"):
            goto_home()
        st.stop()

    if st.button("← Back to Home"):
        goto_home()

    data, err = api_get_json(f"/movie/id/{tmdb_id}")

    if err or not data:
        st.error(f"Details failed: {err}")
        st.stop()

    left, right = st.columns([1, 2.4])

    with left:
        if data.get("poster_url"):
            st.image(data["poster_url"], use_container_width=True)

    with right:
        st.markdown(f"## {data.get('title','')}")
        st.write(f"Release: {data.get('release_date','-')}")
        st.write("Genres:", ", ".join([g["name"] for g in data.get("genres", [])]))
        st.write("---")
        st.write(data.get("overview","No overview"))

    if data.get("backdrop_url"):
        st.image(data["backdrop_url"], use_container_width=True)

    st.divider()
    st.markdown("### Recommended")

    bundle, err2 = api_get_json("/movie/search", {
        "query": data.get("title"),
        "tfidf_top_n": 12,
        "genre_limit": 12
    })

    if not err2 and bundle:
        poster_grid(
            bundle.get("genre_recommendations", []),
            cols=grid_cols,
            key_prefix="rec"
        )
    else:
        st.warning("No recommendations available.")