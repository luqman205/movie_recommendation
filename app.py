import streamlit as st
import pandas as pd
import pickle
import requests

# TMDB API Key
API_KEY = "abfc7b063f3fd9a14e876d43615e30f4"
BASE_URL = "https://api.themoviedb.org/3"


def fetch_movie_details(movie_id):
    """Fetch movie details (poster, overview, rating, release date, url)"""
    url = f"{BASE_URL}/movie/{movie_id}?api_key={API_KEY}&language=en-US"
    response = requests.get(url)
    data = response.json()

    poster_path = data.get("poster_path", "")
    poster_url = "https://image.tmdb.org/t/p/w500/" + poster_path if poster_path else ""
    overview = data.get("overview", "No description available.")
    rating = data.get("vote_average", "N/A")
    release_date = data.get("release_date", "Unknown")
    tmdb_url = f"https://www.themoviedb.org/movie/{movie_id}"

    return poster_url, overview, rating, release_date, tmdb_url


def recommend(movie):
    """Recommend top 5 movies"""
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])

    recommendations = []
    for i in distances[1:6]:
        movie_id = movies.iloc[i[0]].movie_id
        title = movies.iloc[i[0]].title
        poster, overview, rating, release_date, url = fetch_movie_details(movie_id)
        recommendations.append({
            "title": title,
            "poster": poster,
            "overview": overview,
            "rating": rating,
            "release_date": release_date,
            "url": url
        })
    return recommendations


# Load movie data
movies_dict = pickle.load(open('movie_list_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

# Load similarity data
similarity = pickle.load(open('similarity.pkl', 'rb'))

# Streamlit UI
st.set_page_config(page_title="Movie Recommender 🎬", layout="wide")
st.markdown(
    """
    <style>
    .movie-card {
        background: #1e1e1e;
        padding: 15px;
        border-radius: 15px;
        text-align: center;
        color: white;
        transition: transform 0.2s;
    }
    .movie-card:hover {
        transform: scale(1.05);
        background: #292929;
    }
    .movie-title {
        font-size: 18px;
        font-weight: bold;
        margin-top: 10px;
    }
    .movie-info {
        font-size: 14px;
        margin: 5px 0;
        color: #bbb;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("🎥 Movie Recommendation System")
st.markdown("**Find movies similar to your favorites! Powered by TMDB.**")

selected_movie_name = st.selectbox(
    '🎬 Select Your Favorite Movie',
    movies['title'].values
)

if st.button('🔍 Recommend Movies'):
    with st.spinner("Fetching recommendations... 🍿"):
        recommendations = recommend(selected_movie_name)

    st.subheader("✨ Top 5 Recommended Movies:")

    # Responsive grid (2 per row on laptop, 1 per row on mobile)
    cols = st.columns(5)  # Adjust to 5 columns
    for idx, rec in enumerate(recommendations):
        with cols[idx % 5]:  # place in grid
            st.markdown(
                f"""
                <div class="movie-card">
                    <a href="{rec['url']}" target="_blank">
                        <img src="{rec['poster']}" style="border-radius:12px; width:100%;">
                    </a>
                    <div class="movie-title">{rec['title']}</div>
                    <div class="movie-info">⭐ {rec['rating']} | 📅 {rec['release_date']}</div>
                    <p style="font-size:12px; color:#aaa;">{rec['overview'][:150]}...</p>
                </div>
                """,
                unsafe_allow_html=True
            )
