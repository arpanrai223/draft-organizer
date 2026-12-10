import streamlit as st
from draft import Series, CHAMPIONS

st.title("Fearless Draft Organizer")

if "series" not in st.session_state:
    st.session_state.series = Series(best_of=3)
series = st.session_state.series

# Dashboard cards
s = series.summary()
c1, c2, c3 = st.columns(3)
c1.metric("Total", s["total"])
c2.metric("Locked", s["locked"])
c3.metric("Available", s["available"])

# Availability per role
st.subheader("Available by role")
roles = ["top", "jungle", "mid", "bottom", "support"]
for col, role in zip(st.columns(5), roles):
    col.metric(role.title(), len(series.available(role=role)))

# Record a game
st.subheader("Record a game")
options = series.available()
team_a = st.multiselect("Team A picks", options, max_selections=5)
team_b = st.multiselect("Team B picks", options, max_selections=5)

if st.button("Save game"):
    if set(team_a) & set(team_b):
        st.error("A champion can't be picked by both teams in the same game")
    else:
        try:
            series.record_game(team_a, team_b)
            st.rerun()
        except ValueError as e:
            st.error(str(e))

st.subheader("Locked champions")
st.write(sorted(series.locked()))