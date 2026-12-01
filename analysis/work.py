"""Axis 5, the work itself: is work actually better? Satisfaction, ease, and which tasks AI helps with.

- JobSat: satisfaction from 0 to 10. We show the mean, like in Sirine's and Tanguy's briefs, because the
  median is 7 or 8 for almost every group and hides the differences. Seen by AI users and non-users.
- JobEase / JobDifficulty: the one factor that made the job easier / harder in the past 6 months.
- JobSatComplacent: only shown to people with a satisfaction of 7 or 8 (docs/01_Takeover.md).
- AIImpact_k and AISat_k: for 7 tasks, how useful AI was and how it changed satisfaction (AI users only).
"""
from __future__ import annotations

import pandas as pd

from src.config import MIN_N

TASKS = ["Design", "Implementation", "Review", "Debugging/refactoring", "Documentation",
         "Architecture exploration", "Communication"]

USEFUL = {"Very useful", "Useful"}
IMPROVED = {"Greatly improved", "Somewhat improved"}
DECREASED = {"Greatly decreased", "Somewhat decreased"}

CONTEXT_ORDER = ["Never", "Rarely", "Sometimes", "Often", "Very often"]

# Factors of JobEase and JobDifficulty that talk about knowledge and context (our message)
KNOWLEDGE_FACTORS = [
    "Helpful documentation or knowledge sharing",
    "Poor documentation or knowledge sharing",
    "Clear priorities or requirements",
    "Unclear priorities or requirements",
]


def tasks_table(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """For each task: share who found AI useful, share whose satisfaction improved, share whose it decreased.

    Base of "AI was useful": people who rated the task, minus "Not applicable" (they don't do this task
    with AI). Base of the two satisfaction columns: people who answered AISat for the task.
    """
    shares, ns = {}, {}
    for k, task in enumerate(TASKS, start=1):
        impact = df.get(f"AIImpact_{k}", pd.Series(dtype="object")).dropna()
        impact = impact[impact != "Not applicable"]
        sat = df.get(f"AISat_{k}", pd.Series(dtype="object")).dropna()
        n_i, n_s = len(impact), len(sat)
        shares[task] = {
            "AI was useful": impact.isin(USEFUL).mean() if n_i >= MIN_N else float("nan"),
            "Satisfaction improved": sat.isin(IMPROVED).mean() if n_s >= MIN_N else float("nan"),
            "Satisfaction decreased": sat.isin(DECREASED).mean() if n_s >= MIN_N else float("nan"),
        }
        ns[task] = {"AI was useful": n_i, "Satisfaction improved": n_s, "Satisfaction decreased": n_s}
    return pd.DataFrame(shares).T, pd.DataFrame(ns).T


def ease_and_difficulty(df: pd.DataFrame) -> pd.DataFrame:
    """Share choosing each factor in JobEase and in JobDifficulty, side by side.

    The two questions have the same list in a positive and a negative form, so we put each pair on one
    line (for example "Helpful documentation" and "Poor documentation").
    """
    pairs = [
        ("Access to the right tools or platforms", "Lack of access to the right tools or platforms", "Tools and platforms"),
        ("Supportive teammates, managers, or mentors", "Lack of support from teammates, managers, or mentors", "Support from people"),
        ("Clear priorities or requirements", "Unclear priorities or requirements", "Priorities and requirements"),
        ("Better processes, workflows, or coordination", "Inefficient processes, workflows, or coordination", "Processes and coordination"),
        ("Enough time, staffing, or resources", "Not enough time, staffing, or resources", "Time and staffing"),
        ("Helpful documentation or knowledge sharing", "Poor documentation or knowledge sharing", "Documentation and knowledge sharing"),
        ("Reliable systems, infrastructure, or environments", "Unreliable systems, infrastructure, or environments", "Systems and infrastructure"),
        ("Leadership activity or organizational changes", "Leadership activity or organizational changes", "Leadership and changes"),
    ]
    ease = df["JobEase"].dropna()
    hard = df["JobDifficulty"].dropna()
    rows = []
    for good, bad, label in pairs:
        for name, answers, option in [("Made the job easier", ease, good), ("Made the job harder", hard, bad)]:
            n = len(answers)
            count = int((answers == option).sum())
            rows.append({"option": label, "group": name, "count": count, "n": n,
                         "share": count / n if n >= MIN_N else None})
    return pd.DataFrame(rows)
