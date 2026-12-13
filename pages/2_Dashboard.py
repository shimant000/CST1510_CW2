"""
pages/2_Dashboard.py - Week 11: numbers and charts about the repos.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("There is no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# filter by language
languages = sorted(df["language"].dropna().unique())
chosen = st.multiselect("Languages", languages, default=languages)
df = df[df["language"].isin(chosen)]      # keep only the ticked languages

if df.empty:
    st.warning("Pick at least one language.")
    st.stop()

# numbers
col1, col2, col3 = st.columns(3)
col1.metric("Repositories", len(df))
col2.metric("Average stars", round(df["stars"].mean(), 2))
col3.metric("Most stars", df["stars"].max())

# charts
st.subheader("Repositories per language")
st.bar_chart(df["language"].value_counts())

st.subheader("Average stars per language")
st.bar_chart(df.groupby("language")["stars"].mean())
