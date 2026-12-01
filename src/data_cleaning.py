"""Prepare the raw answers: fix impossible numbers and add the columns the whole app shares.

Answer strings are never changed, so every chart keeps the exact wording of the survey.
Thresholds and groups come from src/config.py.
"""
from __future__ import annotations

import pandas as pd

from src.config import EXPERIENCE_BINS, EXPERIENCE_COLUMN, EXPERIENCE_LABELS, NO_AI_ANSWER, NUMERIC_RULES


def clean_numeric(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col, (rule, limit) in NUMERIC_RULES.items():
        if col not in out:
            continue
        values = pd.to_numeric(out[col], errors="coerce")
        if rule == "clip":
            values = values.clip(upper=limit)
        else:
            values = values.where(values <= limit)
        out[col] = values
    return out


def ai_user_flag(aiselect: pd.Series) -> pd.Series:
    """True = uses AI, False = chose "I don't use AI tools", missing = did not answer AISelect.

    Definition from docs/02_framing.md: an AI user answered AISelect and did not choose
    "I don't use AI tools". If both were ticked, the person counts as a non-user.
    """
    def flag(value):
        if pd.isna(value):
            return pd.NA
        return NO_AI_ANSWER not in [x.strip() for x in str(value).split(";")]

    return aiselect.map(flag).astype("boolean")


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Raw answers -> the common dataset used by every page."""
    out = clean_numeric(df)
    out["ai_user"] = ai_user_flag(out["AISelect"])
    out["experience"] = pd.cut(out[EXPERIENCE_COLUMN], bins=EXPERIENCE_BINS, labels=EXPERIENCE_LABELS)
    out["in_france"] = out["Country"].eq("France")
    return out
