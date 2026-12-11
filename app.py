
import os
import html
import pickle
from pathlib import Path

import requests
import streamlit as st


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CineMatch | Movie Recommender",
    page_icon="🎬",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "model"

MOVIE_PATH = MODEL_DIR / "movie_list.pkl"
SIMILARITY_PATH = MODEL_DIR / "similarity.pkl"

TMDB_IMAGE_URL = "https://image.tmdb.org/t/p/w500"
TMDB_API_URL = "https://api.themoviedb.org/3/movie/{}"

PLACEHOLDER = (
    "https://placehold.co/500x750/171923/FFFFFF?text=Poster+Unavailable"
)


# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown("""
<style>
    .stApp {
        background:
            radial-gradient(circle at top right, #252047 0%, transparent 35%),
            linear-gradient(135deg, #0b0b14, #151522);
        color: #ffffff;
    }

    .block-container {
        max-width: 1250px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .hero {
        text-align: center;
        padding: 35px 10px 25px 10px;
    }

    .hero-title {
        font-size: 52px;
        font-weight: 800;
        letter-spacing: -2px;
        color: #ffffff;
        margin-bottom: 5px;
    }

    .hero-title span {
        color: #a78bfa;
    }

    .hero-subtitle {
        color: #a1a1b5;
        font-size: 17px;
    }

    .section-title {
        font-size: 27px;
        font-weight: 700;
        color: #ffffff;
        margin-top: 25px;
        margin-bottom: 15px;
    }

    .movie-title {
        color: #ffffff;
        font-size: 16px;
        font-weight: 650;
        text-align: center;
        margin-top: 12px;
        min-height: 45px;
    }

    .movie-rank {
        color: #a78bfa;
        font-size: 12px;
        text-align: center;
        font-weight: 700;
        letter-spacing: 1px;
    }

    div[data-testid="stSelectbox"] {
        background: rgba(255,255,255,0.04);
        border-radius: 12px;
    }

    .stButton > button {
        width: 100%;
        height: 48px;
        border-radius: 12px;
        border: none;
        background: linear-gradient(90deg, #7c3aed, #a78bfa);
        color: white;
        font-weight: 700;
        font-size: 16px;
        transition: 0.3s ease;
    }

    .stButton > button:hover {
        background: linear-gradient(90deg, #6d28d9, #8b5cf6);
        transform: translateY(-2px);
    }

    div[data-testid="stImage"] img {
        border-radius: 12px;
    }

    .footer {
        text-align: center;
        color: #77778b;
        margin-top: 60px;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. TMDB API CONFIGURATION
# ==========================================

def get_api_key():
    """Read API key from Streamlit secrets or environment."""

    try:
        key = st.secrets.get("TMDB_API_KEY", "")
    except Exception:
        key = ""

    return key or os.getenv("TMDB_API_KEY", "")


TMDB_API_KEY = get_api_key()


# ==========================================
# 4. LOAD ML MODELS
# ==========================================

@st.cache_resource
def load_models():

    if not MOVIE_PATH.exists():
        raise FileNotFoundError(f"Missing file: {MOVIE_PATH}")

    if not SIMILARITY_PATH.exists():
        raise FileNotFoundError(f"Missing file: {SIMILARITY_PATH}")

    with open(MOVIE_PATH, "rb") as file:
        movies_data = pickle.load(file)

    with open(SIMILARITY_PATH, "rb") as file:
        similarity_data = pickle.load(file)

    required_columns = {"title", "movie_id"}

    if not required_columns.issubset(movies_data.columns):
        raise ValueError("Movie dataset must contain title and movie_id columns.")

    if len(movies_data) != len(similarity_data):
        raise ValueError("Movie dataset and similarity matrix sizes do not match.")

    return movies_data, similarity_data


try:
    movies, similarity = load_models()

except Exception as error:
    st.error(f"Unable to load recommendation model: {error}")
    st.stop()


# ==========================================
# 5. FETCH MOVIE POSTER
# ==========================================

@st.cache_data(ttl=86400, show_spinner=False)
def fetch_poster(movie_id, api_key):

    if not api_key:
        return PLACEHOLDER

    try:
        url = TMDB_API_URL.format(movie_id)

        response = requests.get(
            url,
            params={
                "api_key": api_key,
                "language": "en-US"
            },
            timeout=8
        )

        response.raise_for_status()

        data = response.json()
        poster_path = data.get("poster_path")

        if poster_path:
            return f"{TMDB_IMAGE_URL}{poster_path}"

        return PLACEHOLDER

    except (requests.RequestException, ValueError):
        return PLACEHOLDER


# ==========================================
# 6. MOVIE RECOMMENDATION ENGINE
# ==========================================

def recommend(movie_title):

    matched_movies = movies.index[
        movies["title"].astype(str) == movie_title
    ]

    if len(matched_movies) == 0:
        return []

    movie_index = int(matched_movies[0])

    distances = sorted(
        enumerate(similarity[movie_index]),
        key=lambda item: float(item[1]),
        reverse=True
    )

    recommendations = []

    for index, score in distances:

        # Skip the selected movie
        if index == movie_index:
            continue

        movie = movies.iloc[index]

        recommendations.append({
            "title": str(movie["title"]),
            "movie_id": movie["movie_id"],
            "poster": fetch_poster(
                movie["movie_id"],
                TMDB_API_KEY
            )
        })

        if len(recommendations) == 5:
            break

    return recommendations


# ==========================================
# 7. APPLICATION HEADER
# ==========================================

st.markdown("""
<div class="hero">

    <div class="hero-title">
        Cine<span>Match</span> 🎬
    </div>

    <div class="hero-subtitle">
        Discover movies that match your taste.
        Your next favorite film is just one click away.
    </div>

</div>
""", unsafe_allow_html=True)


# ==========================================
# 8. MOVIE SELECTION SECTION
# ==========================================

st.markdown(
    '<div class="section-title">🍿 Find Your Next Movie</div>',
    unsafe_allow_html=True
)

st.caption(
    f"Explore recommendations from {len(movies):,} movies."
)

selected_movie = st.selectbox(
    "Choose a movie you already love",
    movies["title"].dropna().astype(str).tolist(),
    index=0
)

recommend_button = st.button(
    "✨ Show My Recommendations"
)


# ==========================================
# 9. DISPLAY RECOMMENDATIONS
# ==========================================

if "recommendations" not in st.session_state:
    st.session_state.recommendations = []

if "selected_title" not in st.session_state:
    st.session_state.selected_title = None


if recommend_button:

    with st.spinner("Finding movies you'll love... 🎬"):

        try:
            results = recommend(selected_movie)

            st.session_state.recommendations = results
            st.session_state.selected_title = selected_movie

        except Exception as error:
            st.error(f"Something went wrong: {error}")


# Display saved recommendations

if st.session_state.recommendations:

    st.markdown("---")

    st.markdown(
        f"""
        <div class="section-title">
            🎯 Movies Similar to {html.escape(st.session_state.selected_title)}
        </div>
        """,
        unsafe_allow_html=True
    )

    recommendations = st.session_state.recommendations

    if not recommendations:
        st.warning("No similar movies found. Try another movie.")

    else:

        columns = st.columns(len(recommendations))

        for rank, (column, movie) in enumerate(
            zip(columns, recommendations), start=1
        ):

            with column:

                st.markdown(
                    f'<div class="movie-rank">RECOMMENDATION #{rank}</div>',
                    unsafe_allow_html=True
                )

                st.image(
                    movie["poster"],
                    use_container_width=True
                )

                st.markdown(
                    f'<div class="movie-title">{html.escape(movie["title"])}</div>',
                    unsafe_allow_html=True
                )


if not TMDB_API_KEY:
    st.info(
        "TMDB API key is not configured. Recommendations will still work, "
        "but poster images will use placeholders."
    )


# ==========================================
# 10. FOOTER
# ==========================================

st.markdown("""
<div class="footer">
    CineMatch | AI-Powered Movie Recommendation System
    <br>
    Built with Python, Streamlit & TMDB API
</div>
""", unsafe_allow_html=True)
