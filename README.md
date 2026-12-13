# Python Repo Watch

My CST1510 Coursework 2 project. It is a Streamlit app that shows the public GitHub repositories of the Python organisation: their stars, forks, open issues and language.

Data: GitHub API, https://api.github.com/orgs/python/repos

## What it does

- Register and log in (passwords are hashed with bcrypt)
- **Data**: see, search and sort the repos
- **Dashboard**: numbers and charts, filtered by language
- **Manage**: add, edit and delete repos
- **Ask AI**: ask questions about the data (needs a Groq API key)

You have to log in to open these pages.

## How to install and run

```
python -m pip install -r requirements.txt
python fetch_data.py
python load_data.py
streamlit run main.py
```

`fetch_data.py` saves the data to `DATA/raw.csv`, `load_data.py` puts it into the SQLite database, and the last line opens the app.

For Ask AI, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and put your key in it. That file is in `.gitignore`, so it is never uploaded.

## Folders

```
fetch_data.py   gets the data from the API
load_data.py    puts the data into the database
main.py         home page (log in and register)
pages/          Data, Dashboard, Manage and Ask AI
app_model/      database, users, records, login and AI code
DATA/           raw.csv and the database
tests/          the tests
```

## Tests

```
python -m pytest
```

14 tests for login, password hashing, adding, editing, deleting and searching, the AI helper and the DataFetcher class. They don't need internet or an API key.
