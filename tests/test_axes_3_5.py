"""Tests of the calculations of axes 3, 4 and 5 on small fake data (no download)."""
import pandas as pd

from analysis.compare import Measure, ai_intensity, mean_by, measure_share, share_by
from analysis.work import tasks_table


def test_excluded_answers_leave_the_base():
    df = pd.DataFrame({"AITrust": ["Yes"] * 30 + ["No"] * 30 + ["Not sure"] * 40 + [None] * 10})
    s = measure_share(df, Measure("x", "AITrust", ("Yes",), exclude=("Not sure",)))
    assert s.n == 60 and s.share == 0.5


def test_exclusion_works_on_multi_select():
    df = pd.DataFrame({"AIWorkNext": ["Run it locally;Use as-is"] * 60 + ["I do not use AI tools."] * 20})
    s = measure_share(df, Measure("x", "AIWorkNext", ("Use as-is",), exclude=("I do not use AI tools.",)))
    assert s.n == 60 and s.share == 1.0


def test_empty_group_gives_zero_and_no_error():
    df = pd.DataFrame({"AITrust": ["Yes"] * 60, "g": ["a"] * 60})
    out = share_by(df, df["g"], ["a", "b"], Measure("x", "AITrust", ("Yes",), exclude=("Not sure",)))
    b = out.set_index("group").loc["b"]
    assert b["n"] == 0 and pd.isna(b["share"])


def test_ai_intensity():
    df = pd.DataFrame({
        "ai_user": pd.array([True, True, True, False, True], dtype="boolean"),
        "AIFreq_1": ["Weekly", "Daily", "Daily", None, None],
        "AIFreq_2": [None, None, "Weekly", None, None],
        "AIDaily": [None, "1-2 hours/day", "4+ hours/day", None, None],
    })
    assert ai_intensity(df).tolist()[:3] == ["Not every day", "Every day, under 2 h", "Every day, 2 h or more"]
    assert ai_intensity(df).iloc[3:].isna().all()  # non-user, and AI user who skipped AIFreq


def test_mean_is_hidden_under_50():
    df = pd.DataFrame({"JobSat": [8.0] * 60 + [2.0] * 10, "g": ["a"] * 60 + ["b"] * 10})
    out = mean_by(df, df["g"], ["a", "b"], "JobSat").set_index("group")
    assert out.loc["a", "mean"] == 8.0 and pd.isna(out.loc["b", "mean"])


def test_not_applicable_is_not_in_the_usefulness_base():
    df = pd.DataFrame({
        "AIImpact_1": ["Useful"] * 50 + ["No strong opinion"] * 50 + ["Not applicable"] * 100,
        "AISat_1": ["Greatly improved"] * 100 + ["No change"] * 100,
    })
    shares, ns = tasks_table(df)
    assert ns.loc["Design", "AI was useful"] == 100
    assert shares.loc["Design", "AI was useful"] == 0.5
    assert shares.loc["Design", "Satisfaction improved"] == 0.5
