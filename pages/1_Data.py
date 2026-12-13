"""
pages/1_Data.py - Week 11: see the repos, search them and sort them.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import COLUMNS, count_records, get_all_records, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table is not made yet
    st.info("There is no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# search
search_column = st.selectbox("Search in column", COLUMNS)
search_text = st.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

# sort
sort_column = st.selectbox("Sort by", COLUMNS)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
conn.close()
