"""
fetch_data.py - Week 8: get data from an API and save it as DATA/raw.csv.

Run it:  python fetch_data.py
"""

from pathlib import Path

import pandas as pd
import requests

# Settings
URL = "https://api.github.com/orgs/python/repos"
PARAMS = {"per_page": 100}
RECORDS_KEY = None        # GitHub sends a plain list, so there is no key to look inside

RENAME = {
    "stargazers_count": "stars",
    "created_at": "created",
}
KEEP = ["name", "language", "stars", "forks", "open_issues", "created"]
MUST_HAVE = ["language"]  # rows with no language are dropped

RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"   # DATA folder next to this file


def short_date(text):
    """Keep only the date part: "2010-08-31T12:00:00Z" -> "2010-08-31"."""
    return text[:10]


class DataFetcher:
    """Gets data from an API, tidies it into a table and saves it as a CSV."""

    def __init__(self, url, params, records_key=None):
        """Store where the data comes from. The table starts empty."""
        self.url = url
        self.params = params
        self.records_key = records_key
        self.table = None

    def get_data(self):
        """Ask the API for data. Returns the JSON reply, or None if something went wrong."""
        try:
            response = requests.get(self.url, params=self.params, timeout=15)
            response.raise_for_status()          # turns 404, 500 ... into an error
            return response.json()
        except requests.RequestException as error:
            print("Could not get the data:", error)
            return None

    def make_table(self, data):
        """Turn the JSON reply into a pandas table and keep it in self.table."""
        records = data[self.records_key] if self.records_key else data
        self.table = pd.json_normalize(records, sep="_")   # nested data like owner.login becomes owner_login

    def tidy_data(self):
        """Rename, keep and clean the columns of self.table."""
        df = self.table.rename(columns=RENAME)
        df["created"] = df["created"].apply(short_date)
        df = df[KEEP]
        self.table = df.dropna(subset=MUST_HAVE)

    def save_data(self, path):
        """Save self.table as a CSV file."""
        path.parent.mkdir(exist_ok=True)
        self.table.to_csv(path, index=False)
        print(f"Saved {len(self.table)} rows to {path}")

    def run(self, path):
        """Do every step in order. Returns True if the data was saved."""
        data = self.get_data()
        if data is None:
            return False
        self.make_table(data)
        self.tidy_data()
        print(self.table.head())
        self.save_data(path)
        return True


if __name__ == "__main__":
    fetcher = DataFetcher(URL, PARAMS, RECORDS_KEY)
    fetcher.run(RAW_FILE)
