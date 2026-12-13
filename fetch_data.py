"""
fetch_data.py - Week 8: get the Python organisation's repos from the GitHub API
and save them as DATA/raw.csv.

Run it:  python fetch_data.py
"""

from pathlib import Path

import pandas as pd
import requests

URL = "https://api.github.com/orgs/python/repos"
PARAMS = {"per_page": 100}
RENAME = {"stargazers_count": "stars", "created_at": "created"}
KEEP = ["name", "language", "stars", "forks", "open_issues", "created"]
RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"


def short_date(text):
    """Keep only the date: "2010-08-31T12:00:00Z" -> "2010-08-31"."""
    return text[:10]


class DataFetcher:
    """Gets the data from the API, cleans it and saves it as a CSV file."""

    def __init__(self, url, params):
        self.url = url
        self.params = params
        self.table = None

    def get_data(self):
        """Ask the API for the data. Returns None if it goes wrong."""
        try:
            response = requests.get(self.url, params=self.params, timeout=15)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            print("Could not get the data:", error)
            return None

    def make_table(self, data):
        """Turn the list of repos into a pandas table."""
        self.table = pd.DataFrame(data)

    def tidy_data(self):
        """Rename columns, keep the ones I need and drop repos with no language."""
        df = self.table.rename(columns=RENAME)
        df["created"] = df["created"].apply(short_date)
        df = df[KEEP]
        self.table = df.dropna(subset=["language"])

    def save_data(self, path):
        """Save the table as a CSV file."""
        path.parent.mkdir(exist_ok=True)
        self.table.to_csv(path, index=False)
        print(f"Saved {len(self.table)} rows to {path}")

    def run(self, path):
        """Do every step. Returns True if the data was saved."""
        data = self.get_data()
        if data is None:
            return False
        self.make_table(data)
        self.tidy_data()
        self.save_data(path)
        return True


if __name__ == "__main__":
    fetcher = DataFetcher(URL, PARAMS)
    fetcher.run(RAW_FILE)
