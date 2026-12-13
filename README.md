# Python Repo Watch

This is my CST1510 Coursework 2 project. It is a small Streamlit app that shows data about the public GitHub repositories of the Python organisation, like how many stars, forks and open issues each one has, and which programming language it uses.

I built it step by step from Week 8 to Week 12.

## What the app does

- Gets the repository data from the GitHub API and saves it as a CSV file
- Stores the data in a SQLite database
- Lets you register and log in (passwords are hashed with bcrypt)
- **Data** page: view, search and sort the repositories
- **Dashboard** page: a few numbers and charts, with filters
- **Manage** page: add, edit and delete rows
- **Ask AI** page: ask questions about the data (needs an API key)

You have to log in before you can open any of the pages.

## Data

GitHub REST API: https://api.github.com/orgs/python/repos

## How to install and run

Install the libraries (they are listed in `requirements.txt`):

```
python -m pip install -r requirements.txt
```

Then run these one after the other:

```
python fetch_data.py
python load_data.py
streamlit run main.py
```

`fetch_data.py` downloads the data into `DATA/raw.csv`, `load_data.py` puts it into the database, and `streamlit run main.py` opens the app in the browser.

For the Ask AI page, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and put your API key in it. The secrets file is in `.gitignore`, so it is never uploaded.

## Folder structure

```
fetch_data.py     gets the data from the API (DataFetcher class)
load_data.py      puts the data into the database
main.py           home page: log in and register
pages/            the Data, Dashboard, Manage and Ask AI pages
app_model/        database, users, records, login session and AI code
DATA/             raw.csv (the database file app.db is made here too)
tests/            the tests
```

## Tests

```
python -m pytest
```

There are 14 tests. They check register and login, that passwords are not saved as plain text, adding, editing, deleting and searching rows, that unknown column names are blocked, the AI helper (with a fake AI client) and the DataFetcher class. They don't need the internet or an API key.
