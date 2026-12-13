"""
session.py - Week 11: remember who is logged in.
st.session_state keeps its values when Streamlit reruns the page.
"""

import streamlit as st


def init_session():
    """Set the login values the first time."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""


def log_in(username):
    st.session_state["logged_in"] = True
    st.session_state["username"] = username


def log_out():
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""


def require_login():
    """Stop the page if nobody is logged in."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()
    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")
