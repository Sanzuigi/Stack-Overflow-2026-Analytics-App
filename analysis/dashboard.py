"""Numbers of the main dashboard (docs/02_framing.md, section 5) and the test of our message (section 2).

The definitions of the four numbers are in src/config.py (KPIS).
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.config import KPIS, Kpi
from src.metrics import Share, ShareTable, median_of, option_shares, share_of


def kpi_values(df: pd.DataFrame) -> list[tuple[Kpi, Share]]:
    return [(k, share_of(df, k.column, list(k.options))) for k in KPIS]


def where_people_look(df: pd.DataFrame) -> ShareTable:
    """Answers: what respondents turn to first to find answers (top 3, several answers)."""
    return option_shares(df, "Answers", multi=True)


@dataclass
class GroupResult:
    group: str
    context_late: Share
    hours_median: float | None
    hours_n: int


def message_check(df: pd.DataFrame) -> list[GroupResult]:
    """Compare AI users and non-users on the two questions both groups saw (ContextFreq, KnowledgeA).

    Framing: if AI users find context too late as often as the others (or more), the message holds;
    if they say it happens a lot less, the message is weaker and the app has to say it.
    """
    results = []
    for name, value in [("AI users", True), ("Non-users", False)]:
        part = df[df["ai_user"] == value]
        hours, hours_n = median_of(part, "KnowledgeA")
        results.append(GroupResult(
            group=name,
            context_late=share_of(part, "ContextFreq", ["Often", "Very often"]),
            hours_median=hours,
            hours_n=hours_n,
        ))
    return results
