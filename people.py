"""Axis 1, the people: who struggles most to find the knowledge they need?

Two questions measure the struggle, and both were seen by AI users and non-users:
- ContextFreq: how often you find important context only after starting or finishing a task
  ("Often" + "Very often" = finds context too late, same definition as the dashboard);
- KnowledgeA: hours per week spent looking for information (median, values over 168 h removed).
ContextProblems says what makes it hard.

The checks come from our individual briefs: show the n of every group, look at who answered
the question (coverage), and see if a gap still holds inside each experience group.
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from analysis.compare import group_column
from src.charts import HIGHLIGHT, PRIMARY, _wrap, add_caption
from src.config import EXPERIENCE_LABELS, MIN_N
from src.metrics import Share, median_of, share_of, split_options

LATE = ["Often", "Very often"]
RARELY = ["Rarely", "Never"]
# Answers of ContextProblems that are not a problem, left out of the chart
NOT_A_PROBLEM = {"Not applicable", "Other, please specify", "I usually have the context I need"}


def late_share(df: pd.DataFrame) -> Share:
    return share_of(df, "ContextFreq", LATE)


def compare_groups(df: pd.DataFrame, by: str) -> pd.DataFrame:
    """One row per group: size, coverage of ContextFreq, share finding context too late, median hours."""
    groups, order = group_column(df, by)
    rows = []
    for name in order:
        part = df[groups == name]
        late = late_share(part)
        hours, hours_n = median_of(part, "KnowledgeA")
        rows.append({
            "group": name,
            "respondents": len(part),
            "answered ContextFreq": late.n,
            "coverage": late.n / len(part) if len(part) else float("nan"),
            "late_share": late.share,
            "late_n": late.n,
            "hours_median": hours,
            "hours_n": hours_n,
        })
    return pd.DataFrame(rows)


def late_by_experience_and_ai(df: pd.DataFrame) -> pd.DataFrame:
    """Share finding context too late for AI users and non-users inside each experience group.

    Same idea as the stratified figure of our briefs: if the gap between AI users and non-users
    is there in every experience group, it is not only because the two groups have a different
    experience.
    """
    rows = []
    for exp in EXPERIENCE_LABELS:
        for name, value in [("AI users", True), ("Non-users", False)]:
            part = df[(df["experience"] == exp) & (df["ai_user"] == value)]
            s = late_share(part)
            rows.append({"experience": exp, "group": name, "share": s.share, "n": s.n})
    return pd.DataFrame(rows)


def problems_by_frequency(df: pd.DataFrame, top: int = 10) -> pd.DataFrame:
    """What makes it hard to get context, for people who find it too late often vs rarely.

    Base of each group: people of that group who answered ContextProblems.
    """
    groups = {
        "Find context too late often or very often": df[df["ContextFreq"].isin(LATE)],
        "Rarely or never": df[df["ContextFreq"].isin(RARELY)],
    }
    answered_all = df[df["ContextProblems"].notna()]
    overall = split_options(answered_all["ContextProblems"]).explode().value_counts()
    options = [o for o in overall.index if o not in NOT_A_PROBLEM][:top]

    rows = []
    for name, part in groups.items():
        base = part[part["ContextProblems"].notna()]
        n = len(base)
        picked = split_options(base["ContextProblems"]).explode().value_counts()
        for o in options:
            count = int(picked.get(o, 0))
            rows.append({"option": o, "group": name, "count": count, "n": n,
                         "share": count / n if n >= MIN_N else None})
    return pd.DataFrame(rows)


def problems_chart(
    data: pd.DataFrame,
    title: str,
    caption_text: str,
    x_title: str = "% of the group who chose this problem (several answers possible)",
) -> go.Figure:
    """Two bars per answer, one per group (here: people who find context too late often, and people
    who rarely do). Axis 5 reuses it for the factors that made the job easier and harder."""
    fig = go.Figure()
    options = list(dict.fromkeys(data["option"]))[::-1]
    for (name, part), color in zip(data.groupby("group", sort=False), [HIGHLIGHT, PRIMARY]):
        part = part.set_index("option").reindex(options)
        n = int(part["n"].iloc[0])
        vals = [None if v is None or pd.isna(v) else v * 100 for v in part["share"]]
        fig.add_bar(
            x=vals, y=[_wrap(o, 45) for o in options], orientation="h",
            name=f"{name} (n = {n:,})", marker_color=color,
            text=[("" if v is None else f"{v:.0f} %") for v in vals], textposition="outside",
            cliponaxis=False,
        )
    fig.update_layout(
        title=title, barmode="group",
        xaxis=dict(title=x_title, ticksuffix=" %"),
        yaxis=dict(automargin=True),
        legend=dict(orientation="h", y=1.02, x=0, yanchor="bottom"),
        height=60 * len(options) + 200,
    )
    return add_caption(fig, caption_text)
