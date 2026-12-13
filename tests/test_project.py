"""
tests/test_project.py - Week 12 (optional): automatic checks that need no internet and no API key.

Run them from the CST1510_CW2 folder:  python -m pytest
"""

import pandas as pd

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.records import add_record, count_records, delete_record, get_all_records, search_records, update_record
from app_model.schema import create_user_table
from app_model.users import get_user, login_user, register_user
from fetch_data import DataFetcher


def make_db(tmp_path):
    """A fresh, empty database in a temporary folder for each test."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    conn = make_db(tmp_path)
    pd.DataFrame({"name": ["a", "b"], "score": [1.0, 2.0]}).to_sql("records", conn, index=False)
    return conn


# ---- users ---------------------------------------------------------------------

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True


def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert register_user(conn, "ANNA", "longenough1")[0] is False


def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert "longenough1" not in get_user(conn, "anna")[2]


# ---- data ----------------------------------------------------------------------

def test_add_update_delete(tmp_path):
    conn = make_records(tmp_path)
    add_record(conn, {"name": "c", "score": 3.0})
    assert count_records(conn) == 3
    update_record(conn, 1, "score", 9.0)
    assert get_all_records(conn).iloc[0]["score"] == 9.0
    delete_record(conn, 1)
    assert count_records(conn) == 2


def test_search_finds_a_known_row(tmp_path):
    conn = make_records(tmp_path)
    assert len(search_records(conn, "name", "a")) == 1


def test_unknown_column_is_blocked(tmp_path):
    conn = make_records(tmp_path)
    try:
        search_records(conn, "score; DROP TABLE records", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass


# ---- AI (no network: a fake client stands in) -----------------------------------

# The real reply is read as response.choices[0].message.content,
# so these three small classes copy that shape.
class FakeMessage:
    def __init__(self):
        self.content = "fake answer"


class FakeChoice:
    def __init__(self):
        self.message = FakeMessage()


class FakeResponse:
    def __init__(self):
        self.choices = [FakeChoice()]


class FakeClient:
    """Pretends to be the AI client and remembers what it was sent."""

    def __init__(self):
        self.sent = None
        self.chat = self           # so client.chat.completions.create(...) works
        self.completions = self

    def create(self, model, messages, temperature):
        self.sent = messages
        return FakeResponse()


def test_summary_mentions_rows_and_columns():
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "x" in text


def test_summary_counts_the_categories():
    text = build_data_summary(pd.DataFrame({"kind": ["cat", "cat", "dog"]}))
    assert "cat: 2" in text and "dog: 1" in text


def test_ask_ai_sends_the_question_and_returns_the_answer():
    client = FakeClient()
    answer = ask_ai("How many rows?", pd.DataFrame({"x": [1, 2]}), client=client)
    assert answer == "fake answer"
    assert client.sent[-1] == {"role": "user", "content": "How many rows?"}


def test_ask_ai_without_a_key_does_not_crash():
    assert "No API key" in ask_ai("hi", pd.DataFrame({"x": [1]}))


# ---- DataFetcher (no network: fake API data) --------------------------------

FAKE_REPOS = [
    {"name": "cpython", "language": "Python", "stargazers_count": 70000, "forks": 30000,
     "open_issues": 9000, "created_at": "2017-02-10T19:23:51Z", "owner": {"login": "python"}},
    {"name": "no-language", "language": None, "stargazers_count": 5, "forks": 1,
     "open_issues": 0, "created_at": "2020-01-01T00:00:00Z", "owner": {"login": "python"}},
]


def test_fetcher_tidies_the_table():
    fetcher = DataFetcher("http://example.invalid", {})
    fetcher.make_table(FAKE_REPOS)
    fetcher.tidy_data()
    assert list(fetcher.table.columns) == ["name", "language", "stars", "forks", "open_issues", "created"]
    assert len(fetcher.table) == 1                      # the row with no language is dropped
    assert fetcher.table.iloc[0]["created"] == "2017-02-10"


def test_fetcher_saves_a_csv(tmp_path):
    fetcher = DataFetcher("http://example.invalid", {})
    fetcher.make_table(FAKE_REPOS)
    fetcher.tidy_data()
    fetcher.save_data(tmp_path / "DATA" / "raw.csv")
    assert len(pd.read_csv(tmp_path / "DATA" / "raw.csv")) == 1


def test_fetcher_returns_false_when_the_api_fails(tmp_path):
    fetcher = DataFetcher("http://localhost:1/nothing-here", {})
    assert fetcher.run(tmp_path / "raw.csv") is False
    assert not (tmp_path / "raw.csv").exists()
