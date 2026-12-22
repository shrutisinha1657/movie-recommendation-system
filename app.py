
import streamlit as st
import pickle
import requests
import base64
from sklearn.metrics.pairwise import cosine_similarity

# OMDb API Key
API_KEY = st.secrets["OMDB_API_KEY"]


# Background Image
def get_base64_of_bin_file(bin_file):
    with open(bin_file, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()


bin_str = get_base64_of_bin_file("background.jpg")


# Load saved recommendation data
movies = pickle.load(open('movie_list.pkl', 'rb'))
vectors = pickle.load(open('vectors.pkl', 'rb'))

movies_list = movies['title'].values


# Website Styling
st.markdown(f"""
<style>
.stApp {{
    background-image: linear-gradient(
        rgba(8, 10, 25, 0.72),
        rgba(8, 10, 25, 0.82)
    ),
    url("data:image/jpeg;base64,{bin_str}");

    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}}

h1, h2, h3, p {{
    color: white;
}}
</style>
""", unsafe_allow_html=True)


# Website Title
st.title('Movie Recommender System')


# Movie Selection
selected_movie_name = st.selectbox(
    "Select a movie",
    movies_list
)


# Featured Movie
response = requests.get(
    "https://www.omdbapi.com/",
    params={"apikey": API_KEY, "t": selected_movie_name},
    timeout=10
)

featured = response.json()

st.subheader("Featured Movie")

col1, col2 = st.columns([1, 3])

with col1:
    if featured.get("Poster") and featured["Poster"] != "N/A":
        st.image(featured["Poster"], width=200)

with col2:
    st.title(featured.get("Title", selected_movie_name))
    st.write("Year:", featured.get("Year", "N/A"))
    st.write("Genre:", featured.get("Genre", "N/A"))
    st.write(featured.get("Plot", "No description available."))


# Recommendation Function
def recommend(movie):

    movie_index = movies[movies['title'] == movie].index[0]

    distances = cosine_similarity(
        vectors[movie_index],
        vectors
    ).flatten()

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movies = []

    for i in movies_list:
        recommended_movies.append(movies.iloc[i[0]].title)

    return recommended_movies


# Recommendation Button
if st.button("Recommend"):

    recommendations = recommend(selected_movie_name)

    st.subheader("Recommended Movies")

    cols = st.columns(5)

    for i in range(5):

        movie = recommendations[i]

        response = requests.get(
            "https://www.omdbapi.com/",
            params={"apikey": API_KEY, "t": movie},
            timeout=10
        )

        data = response.json()

        with cols[i]:

            if data.get("Poster") and data["Poster"] != "N/A":
                st.image(data["Poster"], use_container_width=True)
            else:
                st.write("Poster unavailable")

            st.subheader(movie)

            st.write("⭐ IMDb:", data.get("imdbRating", "N/A"))

            st.write("📅 Year:", data.get("Year", "N/A"))

            st.write("🎬 Genre:", data.get("Genre", "N/A"))
