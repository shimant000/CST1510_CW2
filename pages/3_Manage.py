"""
pages/3_Manage.py - Week 11: add, edit and delete repos.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import COLUMNS, add_record, delete_record, update_record
from app_model.session import require_login

st.set_page_config(page_title="Manage", layout="wide")
require_login()

st.title("Manage the data")
conn = connect_database()

NUMBER_COLUMNS = ["stars", "forks", "open_issues"]

add_tab, edit_tab, delete_tab = st.tabs(["Add a repo", "Edit a value", "Delete a repo"])

with add_tab:
    with st.form("add_form"):
        name = st.text_input("Name")
        language = st.text_input("Language")
        stars = st.number_input("Stars", min_value=0, step=1)
        forks = st.number_input("Forks", min_value=0, step=1)
        open_issues = st.number_input("Open issues", min_value=0, step=1)
        created = st.text_input("Created (YYYY-MM-DD)")
        if st.form_submit_button("Add repo"):
            add_record(conn, name, language, stars, forks, open_issues, created)
            st.success("Repo added.")

with edit_tab:
    row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
    column = st.selectbox("Column to change", COLUMNS)
    if column in NUMBER_COLUMNS:
        new_value = st.number_input("New value", min_value=0, step=1)
    else:
        new_value = st.text_input("New value")
    if st.button("Save change"):
        if update_record(conn, row_id, column, new_value):
            st.success("Updated.")
        else:
            st.error("No row has that id.")

with delete_tab:
    delete_id = st.number_input("row_id of the repo to delete", min_value=1, step=1, key="delete_id")
    sure = st.checkbox("Yes, delete it")
    if st.button("Delete repo", disabled=not sure):
        if delete_record(conn, delete_id):
            st.success("Deleted.")
        else:
            st.error("No row has that id.")

conn.close()
