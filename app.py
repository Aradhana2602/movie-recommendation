import streamlit as st
import pickle
import requests
import pandas as pd


# 🎬 Fetch movie poster
def fetch_poster(movie_id):
    url = "https://api.themoviedb.org/3/movie/{}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US".format(movie_id)
    response = requests.get(url)
    data = response.json()
    poster_path = data['poster_path']
    full_path = "https://image.tmdb.org/t/p/w500/" + poster_path
    return full_path


# 🎯 Recommendation function (MODIFIED)
def recommend(movie):
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])

    recommended_movie_names = []
    recommended_movie_posters = []
    recommended_movies_data = []

    for i in distances[1:6]:
        movie_data = movies.iloc[i[0]]
        movie_id = movie_data.movie_id

        recommended_movie_names.append(movie_data.title)
        recommended_movie_posters.append(fetch_poster(movie_id))
        recommended_movies_data.append(movie_data)

    return recommended_movie_names, recommended_movie_posters, pd.DataFrame(recommended_movies_data)


# ⚖️ Bias Detection Function
def detect_bias(recommended_movies):
    overall_avg = movies['popularity'].mean()
    rec_avg = recommended_movies['popularity'].mean()

    bias_score = rec_avg / overall_avg
    return bias_score


# 🎥 UI
st.header("🎬 MOVIE FLIX - Recommendation System")

movies = pickle.load(open("movie_list.pkl", "rb"))
similarity = pickle.load(open("similarity.pkl", "rb"))

movie_list = movies['title'].values
selected_movie = st.selectbox("Type or select a movie from the dropdown list", movie_list)


if st.button("Show Recommendation"):

    names, posters, rec_df = recommend(selected_movie)

    # 🎬 Show recommendations
    st.subheader("🎬 Recommended Movies")
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.text(names[0])
        st.image(posters[0])

    with col2:
        st.text(names[1])
        st.image(posters[1])

    with col3:
        st.text(names[2])
        st.image(posters[2])

    with col4:
        st.text(names[3])
        st.image(posters[3])

    with col5:
        st.text(names[4])
        st.image(posters[4])

    # 🎯 Bias Analysis Section
    st.write("---")
    st.subheader("🎯 Recommendation Bias Analysis")

    bias_score = detect_bias(rec_df)

    st.write("Bias Score:", round(bias_score, 2))

    if bias_score > 1.2:
        st.warning("⚠️ Model favors popular movies")
    else:
        st.success("✅ No strong bias detected")

    # 🎭 Genre Bias (BONUS)
    st.write("Top Genres in Recommendations:")
    st.write(rec_df['genres'].value_counts().head(5))

    st.write(movies.columns)