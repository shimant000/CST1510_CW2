# Python Repo Watch

A small web app that shows the public GitHub repositories of the Python organisation: how many stars, forks and open issues each one has, and which languages they use. It is for anyone in IT who wants a quick look at a project's repositories, and a logged-in user can ask an AI questions about the data.

**Data:** GitHub REST API, repositories of the `python` organisation, https://api.github.com/orgs/python/repos

## Run it

```
python -m pip install -r requirements.txt
python fetch_data.py        # get the data from the API
python load_data.py         # put it in the database
streamlit run main.py       # start the app
```

To use the Ask AI page, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and put your key in it (never upload that file).

## What is in it

| File | Job |
|---|---|
| `fetch_data.py` | the `DataFetcher` class: gets the data from the API and saves `DATA/raw.csv` |
| `load_data.py` | copies it into the database |
| `main.py`, `pages/` | the Streamlit app |
| `app_model/` | the code: database, users, data, login state, AI |
| `tests/` | automatic checks |

## Tests

```
python -m pytest
```

14 tests check register and login, password hashing, adding, editing, deleting and searching rows, blocked unknown columns, the AI helper (with a fake client) and the `DataFetcher` class. They need no internet and no API key.
