"""Shared calculations. Every result carries its base (n), so every figure can show its population.

Rules (docs/01_Takeover.md and docs/02_framing.md):
- the base of a question is the respondents who answered it (a blank cell is never "none");
- multi-select answers are split on ";" and matched exactly, never as substrings;
- a share computed on fewer than MIN_N respondents is hidden.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.config import MIN_N, YEAR

VOLUNTEER_NOTE = (
    "Respondents are volunteers who answered an online survey: "
    "shares describe them, not all developers."
)


@dataclass
class Share:
    """One share with its base. share is None when n < MIN_N (hidden)."""
    count: int
    n: int

    @property
    def hidden(self) -> bool:
        return self.n < MIN_N

    @property
    def share(self) -> float | None:
        return None if self.hidden or self.n == 0 else self.count / self.n


@dataclass
class ShareTable:
    """Share of each answer of a question. table columns: option, count, share (NaN if hidden)."""
    column: str
    table: pd.DataFrame
    n: int
    multi: bool

    @property
    def hidden(self) -> bool:
        return self.n < MIN_N


def answered(df: pd.DataFrame, col: str) -> pd.Series:
    return df[col].notna()


def is_multi_select(series: pd.Series) -> bool:
    """A multi-select column stores several options joined by ";" (no single-choice answer contains ";")."""
    return series.dropna().astype(str).str.contains(";", regex=False).any()


def split_options(series: pd.Series) -> pd.Series:
    """Each cell -> list of selected options. A blank cell gives an empty list."""
    return series.map(lambda v: [] if pd.isna(v) else [x.strip() for x in str(v).split(";") if x.strip()])


def has_option(df: pd.DataFrame, col: str, option: str) -> pd.Series:
    """True when the respondent selected exactly this option."""
    return split_options(df[col]).map(lambda opts: option in opts)


def option_shares(
    df: pd.DataFrame,
    col: str,
    multi: bool | None = None,
    order: list[str] | None = None,
) -> ShareTable:
    """Share of respondents choosing each answer. Base = respondents who answered col.

    For a multi-select question the shares can add up to more than 100 %.
    """
    base = df[answered(df, col)]
    n = len(base)
    if multi is None:
        multi = is_multi_select(base[col])
    values = split_options(base[col]).explode() if multi else base[col]
    counts = values.value_counts()
    if order is not None:
        counts = counts.reindex(order, fill_value=0)
    table = counts.rename_axis("option").reset_index(name="count")
    table["share"] = table["count"] / n if n >= MIN_N else float("nan")
    return ShareTable(column=col, table=table, n=n, multi=multi)


def share_of(df: pd.DataFrame, col: str, options: list[str]) -> Share:
    """Share of the respondents who answered col and chose at least one of the options."""
    base = df[answered(df, col)]
    chosen = split_options(base[col]).map(lambda opts: any(o in opts for o in options)).astype(bool)
    return Share(count=int(chosen.sum()), n=len(base))  # astype(bool): an empty group gives 0, not an error


def median_of(df: pd.DataFrame, col: str) -> tuple[float | None, int]:
    """Median of a numeric column and its base. None when n < MIN_N."""
    values = pd.to_numeric(df[col], errors="coerce").dropna()
    n = len(values)
    return (None if n < MIN_N else float(values.median())), n


def caption(who: str, n: int, year: int = YEAR, note: str | None = None) -> str:
    """Population line shown under every figure: who, which year, how many respondents."""
    text = f"Who: {who} | Year: {year} | n = {n:,} respondents"
    if n < MIN_N:
        text += f" | hidden: fewer than {MIN_N} respondents"
    if note:
        text += f" | {note}"
    return text


def format_share(s: Share | float | None) -> str:
    value = s.share if isinstance(s, Share) else s
    return "hidden (n < 50)" if value is None or pd.isna(value) else f"{value:.1%}"
