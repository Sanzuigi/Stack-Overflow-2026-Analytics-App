"""Tests of the shared rules: bases, exact matching, hidden small groups, filters, cleaning."""
import pandas as pd
import pytest

from src.data_cleaning import NO_AI_ANSWER, prepare
from src.filters import GlobalFilters, apply_filters, describe
from src.metrics import (
    MIN_N, caption, has_option, median_of, option_shares, share_of, split_options,
)


def survey(n_france=60, n_other=60):
    """Small fake survey: France answers 'Often', the others 'Rarely' or skip."""
    rows = []
    for i in range(n_france):
        rows.append({"Country": "France", "ContextFreq": "Often", "AISelect": "General-purpose AI chat tools",
                     "Answers": "Ask an AI agent;Use online search tools", "YearsCode": 3, "Role": "Developer, back-end",
                     "OrgSize": "20 to 99 employees", "KnowledgeA": 8})
    for i in range(n_other):
        rows.append({"Country": "Germany", "ContextFreq": "Rarely" if i % 2 else None, "AISelect": NO_AI_ANSWER,
                     "Answers": "Use online search tools", "YearsCode": 25, "Role": "Student",
                     "OrgSize": None, "KnowledgeA": 4})
    return prepare(pd.DataFrame(rows))


def test_blank_is_not_in_the_base():
    df = survey()
    t = option_shares(df, "ContextFreq")
    assert t.n == 60 + 30  # the 30 blanks are not counted
    often = t.table.set_index("option").loc["Often", "share"]
    assert often == pytest.approx(60 / 90)


def test_multi_select_is_matched_exactly_not_as_substring():
    df = pd.DataFrame({"X": ["Official docs;Stack Overflow", "Product, vendor, or API documentation", None]})
    assert list(has_option(df, "X", "Official docs")) == [True, False, False]
    assert list(has_option(df, "X", "docs")) == [False, False, False]
    assert split_options(df["X"]).iloc[2] == []


def test_multi_select_shares_can_add_up_to_more_than_100():
    t = option_shares(survey(), "Answers")
    assert t.multi
    assert t.table["share"].sum() > 1


def test_small_groups_are_hidden():
    df = survey(n_france=MIN_N - 1, n_other=0)
    s = share_of(df, "ContextFreq", ["Often"])
    assert s.hidden and s.share is None
    assert option_shares(df, "ContextFreq").table["share"].isna().all()
    assert median_of(df, "KnowledgeA")[0] is None


def test_share_of_any_option():
    s = share_of(survey(), "ContextFreq", ["Often", "Very often"])
    assert (s.count, s.n) == (60, 90)


def test_france_filter_and_description():
    df = survey()
    f = GlobalFilters(scope="France")
    assert len(apply_filters(df, f)) == 60
    assert "France" in describe(f)
    assert len(apply_filters(df, GlobalFilters())) == 120


def test_ai_user_flag_follows_the_framing_definition():
    df = survey()
    assert df.loc[df["Country"] == "France", "ai_user"].all()
    assert not df.loc[df["Country"] == "Germany", "ai_user"].any()
    blank = prepare(pd.DataFrame({"AISelect": [None], "YearsCode": [1], "Country": ["France"]}))
    assert pd.isna(blank["ai_user"].iloc[0])


def test_cleaning_drops_impossible_numbers_and_bins_experience():
    raw = pd.DataFrame({"AIToolCount": [2, 10**15], "YearsCode": [3, 100], "AISelect": [None, None],
                        "Country": [None, None], "KnowledgeA": [8, 500]})
    df = prepare(raw)
    assert df["AIToolCount"].tolist()[0] == 2 and pd.isna(df["AIToolCount"].iloc[1])
    assert df["YearsCode"].tolist() == [3, 60]
    assert df["experience"].astype(str).tolist() == ["0-4 years", "20+ years"]
    assert pd.isna(df["KnowledgeA"].iloc[1])


def test_caption_has_who_year_and_n():
    text = caption("respondents in France", 1234)
    assert "2026" in text and "1,234" in text and "France" in text
    assert "hidden" in caption("x", MIN_N - 1)
