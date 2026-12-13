"""
ai.py - Week 12: ask an AI model questions about my data.

Groq (free) and OpenAI both work with the openai library, so only the settings change.
"""

from openai import OpenAI, OpenAIError

# Settings (Groq)
AI_PROVIDER = "groq"
BASE_URL = "https://api.groq.com/openai/v1"
MODEL = "llama-3.3-70b-versatile"
# To use OpenAI instead: AI_PROVIDER = "openai", BASE_URL = None, MODEL = "gpt-4o-mini"

SYSTEM_PROMPT = (
    "You are a careful data assistant inside a small app. You are given a summary "
    "of the app's dataset. Answer using only that summary. If the summary does not "
    "contain the answer, say so instead of guessing. Keep answers short."
)


def build_data_summary(df, sample_rows=5):
    """Turn the table into a short text the AI can read.

    I send a summary, not the whole table: it is cheaper and keeps the data private.
    """
    lines = []
    lines.append(f"The dataset has {len(df)} rows and these columns: {', '.join(df.columns)}.")

    number_columns = list(df.select_dtypes("number").columns)

    # number columns: average, smallest and largest
    for column in number_columns:
        if column != "row_id":
            average = round(df[column].mean(), 2)
            lines.append(f"{column}: average {average}, min {df[column].min()}, max {df[column].max()}")

    # text columns with only a few different values: how many rows of each
    for column in df.columns:
        if column not in number_columns and df[column].nunique() <= 20:
            parts = []
            for value, count in df[column].value_counts().head(10).items():
                parts.append(f"{value}: {count}")
            lines.append(f"Rows per {column}: " + ", ".join(parts))

    lines.append(f"First {sample_rows} rows:")
    lines.append(df.head(sample_rows).to_string(index=False))
    return "\n".join(lines)


def make_client(api_key):
    """Create the AI client."""
    return OpenAI(api_key=api_key, base_url=BASE_URL)


def ask_ai(question, df, api_key=None, history=None, client=None):
    """Ask one question about the data and return the answer as text.

    history is the earlier chat. client can be a fake one in the tests.
    """
    if client is None:
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."
        client = make_client(api_key)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": build_data_summary(df)},
    ]
    if history:
        messages += history
    messages.append({"role": "user", "content": question})

    try:
        response = client.chat.completions.create(model=MODEL, messages=messages, temperature=0.2)
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"
    return response.choices[0].message.content
