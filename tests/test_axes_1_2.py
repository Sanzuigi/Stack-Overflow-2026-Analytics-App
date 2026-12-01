"""Tests of the calculations of axes 1 and 2 on small fake data (no download)."""
import pandas as pd

from analysis.compare import group_column
from analysis.people import compare_groups, late_by_experience_and_ai
from analysis.sources import requirements_table, short, sources_used


def fake_people(n_per_group: int = 60) -> pd.DataFrame:
    rows = []
    for exp, late_every in [("0-4 years", 2), ("20+ years", 4)]:
        for i in range(n_per_group):
            rows.append({
                "experience": exp,
                "ai_user": i % 3 != 0,
                "ContextFreq": "Often" if i % late_every == 0 else "Rarely",
                "KnowledgeA": 5 if exp == "0-4 years" else 10,
            })
    # people who did not see ContextFreq: they must not change the base
    rows += [{"experience": "0-4 years", "ai_user": True, "ContextFreq": None, "KnowledgeA": None}] * 10
    return pd.DataFrame(rows)


def test_share_late_uses_only_people_who_answered():
    out = compare_groups(fake_people(), "Coding experience").set_index("group")
    assert out.loc["0-4 years", "respondents"] == 70
    assert out.loc["0-4 years", "late_n"] == 60          # the 10 blanks are not in the base
    assert round(out.loc["0-4 years", "late_share"], 3) == 0.5
    assert round(out.loc["20+ years", "late_share"], 3) == 0.25
    assert out.loc["0-4 years", "hours_median"] == 5


def test_empty_groups_are_hidden():
    out = compare_groups(fake_people(), "Coding experience").set_index("group")
    assert pd.isna(out.loc["5-9 years", "late_share"])   # nobody in this group


def test_small_cells_hidden_in_the_experience_check():
    strat = late_by_experience_and_ai(fake_people())
    non_users = strat[(strat["group"] == "Non-users") & (strat["experience"] == "0-4 years")]
    assert non_users["n"].iloc[0] == 20 and non_users["share"].isna().iloc[0]  # 20 < 50


def test_ai_use_groups():
    df = pd.DataFrame({"ai_user": pd.array([True, False, None], dtype="boolean")})
    groups, order = group_column(df, "AI use")
    assert order == ["AI users", "Non-users"]
    assert groups.tolist()[:2] == ["AI users", "Non-users"] and pd.isna(groups.iloc[2])


def test_sources_and_ratings_have_their_own_base():
    n = 60
    df = pd.DataFrame({
        "KnowledgeQ": ["Coworkers or teammates;Stack Overflow"] * n + ["Coworkers or teammates"] * n + [None] * 5,
        "KnowledgeAcc_1": ["Very important"] * n + ["Somewhat important"] * n + [None] * 5,
        "KnowledgeAcc_11": ["Important"] * n + [None] * n + [None] * 5,
    })
    table, base = sources_used(df)
    assert base == 2 * n
    shares = table.set_index("option")["share"]
    assert shares["Coworkers or teammates"] == 1.0 and shares["Stack Overflow"] == 0.5

    req, ns = requirements_table(df)
    assert ns.loc[short("Coworkers or teammates"), "Accurate"] == 2 * n
    assert req.loc[short("Coworkers or teammates"), "Accurate"] == 0.5
    assert ns.loc["Stack Overflow", "Accurate"] == n         # only the people who use Stack Overflow
    assert req.loc["Stack Overflow", "Accurate"] == 1.0
