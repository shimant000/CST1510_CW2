"""
ai.py - Week 12: ask an AI questions about the repo data.

Groq works with the openai library, so I use that.
"""

from openai import OpenAI, OpenAIError

BASE_URL = "https://api.groq.com/openai/v1"
MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = (
    "You are a helpful data assistant. You are given a summary of a table of GitHub "
    "repositories. Answer only from that summary. If the answer is not in it, say so. "
    "Keep answers short."
)


def build_data_summary(df):
    """Make a short text about the data for the AI (not the whole table)."""
    lines = []
    lines.append(f"There are {len(df)} repositories.")

    for column in ["stars", "forks", "open_issues"]:
        average = round(df[column].mean(), 2)
        lines.append(f"{column}: average {average}, min {df[column].min()}, max {df[column].max()}")

    parts = []
    for language, count in df["language"].value_counts().items():
        parts.append(f"{language}: {count}")
    lines.append("Repositories per language: " + ", ".join(parts))

    lines.append("First 5 rows:")
    lines.append(df.head(5).to_string(index=False))
    return "\n".join(lines)


def ask_ai(question, df, api_key=None, history=None, client=None):
    """Send the question (and the earlier chat) to the AI and return its answer.

    In the tests a fake client is passed in, so nothing goes online.
    """
    if client is None:
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."
        client = OpenAI(api_key=api_key, base_url=BASE_URL)

    messages = []
    messages.append({"role": "system", "content": SYSTEM_PROMPT})
    messages.append({"role": "system", "content": build_data_summary(df)})
    if history:
        messages += history
    messages.append({"role": "user", "content": question})

    try:
        response = client.chat.completions.create(model=MODEL, messages=messages, temperature=0.2)
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"
    return response.choices[0].message.content
