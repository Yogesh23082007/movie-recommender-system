import pickle

import pandas as pd
import streamlit as st

MAX_RECOMMENDATIONS = 10
TAGLINE = 'Find your next favorite film'


@st.cache_resource(show_spinner=False)
def load_data():
    with open('movies_dict.pkl', 'rb') as f:
        movies = pd.DataFrame(pickle.load(f))
    with open('similarity.pkl', 'rb') as f:
        similarity = pickle.load(f)
    return movies, similarity


def recommend(movie_title, count):
    idx = movies[movies['title'] == movie_title].index[0]
    distances = similarity[idx]
    ranked = sorted(list(enumerate(distances)), reverse=True, key=lambda x: float(x[1]))
    top = ranked[1:count + 1]
    best_score = max(float(d) for _, d in top) or 1.0
    results = []
    for i, score in top:
        results.append(
            {
                'title': movies.iloc[i]['title'],
                'movie_id': int(movies.iloc[i]['id']),
                'score': float(score),
                'match': float(score) / best_score,
            }
        )
    return results


st.set_page_config(page_title='Movie Recommender', page_icon='🎬', layout='wide')

st.markdown(
    """
    <style>
      .hero {padding: 2.2rem 1.6rem 1.4rem; border-radius: 18px;
              background: linear-gradient(120deg,#1b2233 0%,#2a0d10 55%,#0b0f19 100%);
              border: 1px solid #232b3f;}
      .hero h1 {margin: 0; font-size: 2.6rem; font-weight: 800; letter-spacing: .5px;}
      .hero p {margin: .4rem 0 0; color: #9aa3b8; font-size: 1.05rem;}
      .accent {color: #ff4d4f;}
      .rec-card {background:#151a29; border:1px solid #232b3f; border-left:4px solid #e50914;
                 border-radius:14px; padding:1rem 1.2rem; margin-bottom:.8rem;}
      .rec-rank {display:inline-block; background:#e50914; color:#fff; font-weight:700;
                 border-radius:8px; padding:.15rem .55rem; margin-right:.6rem;}
      .rec-title {font-size:1.15rem; font-weight:700; color:#e8eaf0;}
      .rec-meta {color:#9aa3b8; font-size:.9rem; margin-top:.25rem;}
      .pill {display:inline-block; background:#232b3f; color:#c7cede; border-radius:999px;
             padding:.12rem .6rem; font-size:.78rem; margin-right:.35rem;}
      .sidebar-note {color:#9aa3b8; font-size:.9rem; line-height:1.5;}
    </style>
    """,
    unsafe_allow_html=True,
)

movies, similarity = load_data()
titles = movies['title'].tolist()

st.markdown(
    '<div class="hero"><h1>🎬 Movie <span class="accent">Recommender</span></h1>'
    f'<p>{TAGLINE} &mdash; {len(movies):,} movies, similarity-matched in one click.</p></div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown('### 🎬 Movie Recommender')
    st.markdown(
        '<p class="sidebar-note">Pick a movie you liked and get the closest matches '
        'from a content-based model trained on genres, cast, crew and plot keywords.</p>',
        unsafe_allow_html=True,
    )
    st.metric('Movies indexed', f'{len(movies):,}')
    st.caption('Built with Streamlit · data from TMDB')

st.divider()

left, right = st.columns([3, 2])
with left:
    query = st.text_input('Search', placeholder='Type to filter, e.g. “batman”').strip().lower()
    if query:
        options = [t for t in titles if query in t.lower()][:25] or titles[:25]
    else:
        options = titles
    selected_movie = st.selectbox('Movie you liked', options, index=0, help='Start typing above to narrow the list.')
with right:
    count = st.slider('How many suggestions?', 3, MAX_RECOMMENDATIONS, 5, 1)
    get_recs = st.button('🎬  Show recommendations', use_container_width=True, type='primary')

if get_recs and selected_movie:
    recs = recommend(selected_movie, count)
    st.subheader(f'Because you liked “{selected_movie}”')
    st.caption('Match strength is relative to the best suggestion in this list.')
    for rank, rec in enumerate(recs, start=1):
        match_pct = int(round(rec['match'] * 100))
        tmdb_link = f'https://www.themoviedb.org/movie/{rec["movie_id"]}'
        st.markdown(
            f'<div class="rec-card">'
            f'<span class="rec-rank">#{rank}</span>'
            f'<span class="rec-title">{rec["title"]}</span>'
            f'<div class="rec-meta">Match strength: {match_pct}%</div>'
            f'<div class="rec-meta">Match strength: {match_pct}% · '
            f'<a href="{tmdb_link}" target="_blank" style="color:#ff4d4f;">Open on TMDB ↗</a></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
elif not get_recs:
    st.info('Pick a movie on the left and press **Show recommendations** to see similar films here.')
else:
    st.error('Please choose a movie first.')
