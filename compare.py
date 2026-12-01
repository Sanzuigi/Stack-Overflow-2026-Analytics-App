"""Comparing groups of respondents, used by the five axes.

- group_column(): puts each respondent in a group (experience, manager or not, company size, role,
  AI use, AI use intensity, pay).
- Measure, measure_share(), measures_by_group(), share_by(), mean_by(): one number per group, always with its n.
- bar_by_group(): one bar per group, with the n of each group written next to the bar.
- heatmap(): a table of colours, one row per group, one column per answer.
- scale_bars(): answers of a scale kept in their order (from "not at all" to "a lot").

The charts only use Plotly, no Streamlit, like src/charts.py. They are here and not in
src/charts.py so the axis branches don't have to change the shared files.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import plotly.graph_objects as go

from src.charts import HIGHLIGHT, MUTED, PRIMARY, _wrap, add_caption
from src.config import EXPERIENCE_LABELS, MIN_N, ORG_SIZE_ORDER
from src.metrics import Share, ShareTable, share_of, split_options

ICORPM_ORDER = [
    "Individual contributor",
    "Individual contributor in a senior or staff-level role",
    "Both people manager and individual contributor",
    "People manager",
]
TOP_ROLES = 10  # the role list has more than 30 answers, we keep the biggest ones

GROUPINGS = [
    "Coding experience",
    "Manager or individual contributor",
    "Company size",
    "Role",
    "AI use",
    "AI use intensity",
    "Yearly pay",
]

# AI users split by how much they use AI (AIFreq for every day or not, AIDaily for the hours).
# Used in axis 3 and 5 because many AI questions were only seen by AI users (docs/02_framing.md).
INTENSITY_ORDER = ["Not every day", "Every day, under 2 h", "Every day, 2 h or more"]
_DAILY_LOW = {"<1 hour and not every day", "<1 hour every day", "1-2 hours/day"}
_DAILY_HIGH = {"2-4 hours/day", "4+ hours/day"}


def ai_intensity(df: pd.DataFrame) -> pd.Series:
    freq = df[[c for c in df.columns if c.startswith("AIFreq_")]]
    answered = freq.notna().any(axis=1)
    daily = (freq == "Daily").any(axis=1)
    out = pd.Series(pd.NA, index=df.index, dtype="object")
    users = df["ai_user"] == True  # noqa: E712 (nullable boolean)
    out[users & answered & ~daily] = "Not every day"
    out[users & daily & df["AIDaily"].isin(_DAILY_LOW)] = "Every day, under 2 h"
    out[users & daily & df["AIDaily"].isin(_DAILY_HIGH)] = "Every day, 2 h or more"
    return out


def _pay_groups(pay: pd.Series) -> tuple[pd.Series, list[str]]:
    """Four groups of the same size, cut on the pay of the respondents shown."""
    pay = pd.to_numeric(pay, errors="coerce")
    if pay.notna().sum() < 4 * MIN_N:
        return pd.Series(pd.NA, index=pay.index, dtype="object"), []
    q1, q2, q3 = pay.quantile([0.25, 0.5, 0.75])
    labels = [
        f"Lowest quarter (under ${q1 / 1000:,.0f}k)",
        f"Second quarter (${q1 / 1000:,.0f}k to ${q2 / 1000:,.0f}k)",
        f"Third quarter (${q2 / 1000:,.0f}k to ${q3 / 1000:,.0f}k)",
        f"Highest quarter (over ${q3 / 1000:,.0f}k)",
    ]
    groups = pd.cut(pay, [-float("inf"), q1, q2, q3, float("inf")], labels=labels)
    return groups.astype("object"), labels


def group_column(df: pd.DataFrame, by: str) -> tuple[pd.Series, list[str]]:
    """Group of each respondent (missing when they are in none) and the order of the groups."""
    if by == "Coding experience":
        return df["experience"].astype("object"), list(EXPERIENCE_LABELS)
    if by == "Manager or individual contributor":
        return df["ICorPM"], ICORPM_ORDER
    if by == "Company size":
        order = [o for o in ORG_SIZE_ORDER if o != "I don’t know"]
        return df["OrgSize"].where(df["OrgSize"].isin(order)), order
    if by == "Role":
        order = df["Role"].value_counts().head(TOP_ROLES).index.tolist()
        return df["Role"].where(df["Role"].isin(order)), order
    if by == "AI use":
        groups = df["ai_user"].map({True: "AI users", False: "Non-users"}).astype("object")
        return groups, ["AI users", "Non-users"]
    if by == "AI use intensity":
        return ai_intensity(df), INTENSITY_ORDER
    if by == "Yearly pay":
        return _pay_groups(df["ConvertedCompYearly"])
    raise ValueError(f"Unknown grouping: {by}")


# ---- measures: one share with its own base, compared between groups -------------------------

@dataclass(frozen=True)
class Measure:
    """Share of people who chose one of `options` in `column`.

    Base: people who answered the column, minus those whose answer is in `exclude`
    (for example "Not applicable" or "I don't use AI tools", which are not an opinion).
    """
    label: str
    column: str
    options: tuple[str, ...]
    exclude: tuple[str, ...] = ()


def measure_share(df: pd.DataFrame, m: Measure) -> Share:
    base = df[df[m.column].notna()]
    if m.exclude:
        # astype(bool): on an empty group the mask must stay a mask, not select columns
        excluded = split_options(base[m.column]).map(lambda o: any(x in o for x in m.exclude)).astype(bool)
        base = base[~excluded]
    return share_of(base, m.column, list(m.options))


def measures_by_group(df: pd.DataFrame, by: str, measures: list[Measure]):
    """Table of shares (NaN when hidden) and of n: one row per group, one column per measure."""
    groups, order = group_column(df, by)
    shares, ns = {}, {}
    for name in order:
        part = df[groups == name]
        results = {m.label: measure_share(part, m) for m in measures}
        shares[name] = {k: (float("nan") if s.share is None else s.share) for k, s in results.items()}
        ns[name] = {k: s.n for k, s in results.items()}
    labels = [m.label for m in measures]
    return pd.DataFrame(shares).T, pd.DataFrame(ns).T, order, labels


def share_by(df: pd.DataFrame, groups: pd.Series, order: list[str], m: Measure) -> pd.DataFrame:
    """One measure for each group of a ready-made grouping. Columns: group, share, n."""
    rows = []
    for name in order:
        s = measure_share(df[groups == name], m)
        rows.append({"group": name, "share": s.share, "n": s.n})
    return pd.DataFrame(rows)


def mean_by(df: pd.DataFrame, groups: pd.Series, order: list[str], col: str) -> pd.DataFrame:
    """Mean of a numeric column for each group (hidden under MIN_N). Columns: group, mean, n."""
    values = pd.to_numeric(df[col], errors="coerce")
    rows = []
    for name in order:
        v = values[groups == name].dropna()
        rows.append({"group": name, "mean": round(v.mean(), 2) if len(v) >= MIN_N else None, "n": len(v)})
    return pd.DataFrame(rows)


def scale_bars(
    st_table: ShareTable,
    order: list[str],
    title: str,
    caption_text: str,
    highlight: list[str] | None = None,
    labels: dict[str, str] | None = None,
) -> go.Figure:
    """Like bar_shares of src/charts.py, but the answers keep the order of the scale
    (from "not at all" to "a lot") instead of being sorted by size."""
    t = st_table.table.set_index("option").reindex(order).fillna({"count": 0}).reset_index()
    t = t.iloc[::-1]
    highlight = set(highlight or [])
    labels = labels or {}
    colors = [MUTED if st_table.hidden else (HIGHLIGHT if o in highlight else PRIMARY) for o in t["option"]]
    values = (t["share"] * 100).fillna(0)
    fig = go.Figure(go.Bar(
        x=values, y=[_wrap(labels.get(o, o), 45) for o in t["option"]], orientation="h",
        marker_color=colors, text=[("hidden" if st_table.hidden else f"{v:.1f} %") for v in values],
        textposition="outside", cliponaxis=False, customdata=t["count"],
        hovertemplate="%{y}<br>%{x:.1f} % (%{customdata:,} people)<extra></extra>",
    ))
    fig.update_layout(
        title=title, showlegend=False,
        xaxis=dict(title="% of respondents who answered", ticksuffix=" %", rangemode="tozero"),
        yaxis=dict(automargin=True), height=max(280, 46 * len(t) + 150),
    )
    return add_caption(fig, caption_text)


def bar_by_group(
    labels: list[str],
    values: list[float | None],
    ns: list[int],
    title: str,
    caption_text: str,
    x_title: str,
    percent: bool = True,
    unit: str = "",
    reference: float | None = None,
    reference_label: str = "",
) -> go.Figure:
    """Horizontal bars, one per group, in the given order. The highest group is in orange.

    values are shares (0 to 1) when percent is True. None means hidden (n < MIN_N).
    """
    scale = 100 if percent else 1
    vals = [None if v is None or pd.isna(v) else v * scale for v in values]
    shown = [v for v in vals if v is not None]
    # orange only when one group is clearly on top (not when several share the highest value)
    top = max(shown) if len(shown) > 1 and shown.count(max(shown)) == 1 else None
    colors = [MUTED if v is None else (HIGHLIGHT if v == top else PRIMARY) for v in vals]
    texts = []
    for v, n in zip(vals, ns):
        if v is None:
            texts.append(f"hidden (n = {n:,})")
        else:
            texts.append((f"{v:.1f} %" if percent else f"{v:g}{unit}") + f"   n = {n:,}")

    fig = go.Figure(go.Bar(
        x=[0 if v is None else v for v in vals][::-1], y=[_wrap(l, 40) for l in labels][::-1],
        orientation="h", marker_color=colors[::-1], text=texts[::-1], textposition="outside",
        cliponaxis=False, hovertemplate="%{y}<br>%{text}<extra></extra>",
    ))
    if reference is not None:
        fig.add_vline(x=reference * scale, line_dash="dash", line_color=MUTED,
                      annotation_text=reference_label, annotation_position="top")
    longest = max(shown) if shown else 1
    fig.update_layout(
        title=title, showlegend=False,
        xaxis=dict(title=x_title, ticksuffix=" %" if percent else unit, range=[0, longest * 1.35]),
        yaxis=dict(automargin=True),
        height=max(280, 46 * len(labels) + 150),
    )
    return add_caption(fig, caption_text)


def heatmap(
    rows: list[str],
    cols: list[str],
    values: pd.DataFrame,
    ns: pd.DataFrame,
    title: str,
    caption_text: str,
    colorbar_title: str = "%",
) -> go.Figure:
    """Table of colours. values: shares (0 to 1, NaN when hidden), ns: base of each cell."""
    z = values.reindex(index=rows, columns=cols) * 100
    n = ns.reindex(index=rows, columns=cols).fillna(0).astype(int)
    text = [[("hidden" if pd.isna(z.iat[i, j]) else f"{z.iat[i, j]:.0f} %") for j in range(len(cols))]
            for i in range(len(rows))]
    # The colour scale starts just under the smallest value, so differences between cells are visible.
    # It stays light enough for dark text to be readable in every cell.
    low = float(z.min().min()) if z.notna().any().any() else 0.0
    zmin = max(0.0, (low // 10) * 10 - 10)
    col_width = 18 if len(cols) <= 4 else 11  # many columns: narrower names on more lines
    fig = go.Figure(go.Heatmap(
        z=z.values, x=[_wrap(c, col_width) for c in cols], y=[_wrap(r, 40) for r in rows],
        text=text, texttemplate="%{text}", textfont=dict(color="#1A2331"), customdata=n.values,
        colorscale=[[0, "#F3F6FB"], [1, "#6E9BD1"]], zmin=zmin, zmax=100,
        colorbar=dict(title=colorbar_title, ticksuffix=" %"),
        hovertemplate="%{y}<br>%{x}<br>%{text} (n = %{customdata:,})<extra></extra>",
    ))
    # column names are written flat above the table, so the top margin grows with the longest name
    header_lines = max((_wrap(c, col_width).count("<br>") + 1 for c in cols), default=1)
    fig.update_layout(
        title=dict(text=title, y=0.99, yanchor="top"),
        yaxis=dict(autorange="reversed", automargin=True),
        xaxis=dict(side="top", tickangle=0),
        margin=dict(t=70 + 16 * header_lines),
        height=max(300, 44 * len(rows) + 220 + 16 * header_lines),
    )
    return add_caption(fig, caption_text)
