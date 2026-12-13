"""
pages/4_Ask_AI.py - Week 12: chat with an AI about the repo data.
"""

import streamlit as st

from app_model.ai import ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Ask AI", layout="wide")
require_login()

st.title("Ask AI about the data")

# the key is kept in .streamlit/secrets.toml, never in the code
try:
    api_key = st.secrets["AI_API_KEY"]
except Exception:          # no secrets file or no key in it
    api_key = None

if not api_key:
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at console.groq.com.\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

conn = connect_database()
df = get_all_records(conn)
conn.close()

if "chat" not in st.session_state:
    st.session_state["chat"] = []

# show the chat so far
for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Ask a question about the data")
if question:
    with st.chat_message("user"):
        st.write(question)
    with st.spinner("Thinking..."):
        answer = ask_ai(question, df, api_key, st.session_state["chat"])
    with st.chat_message("assistant"):
        st.write(answer)
    st.session_state["chat"].append({"role": "user", "content": question})
    st.session_state["chat"].append({"role": "assistant", "content": answer})
