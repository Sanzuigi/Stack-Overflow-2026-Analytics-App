"""Axis 2, the sources: where does work knowledge come from, and which sources do people trust?

- KnowledgeQ: the sources people use most often for a work question (up to 5).
- KnowledgeAcc_k, KnowledgeTime_k, KnowledgeSource_k: for each source k they picked, how important it is
  that the information is accurate, recent, and that they can check where it came from.
  Only people who picked source k in KnowledgeQ rate it, so every source has its own n.
- AnswersTrust: what makes them trust information they find (top 3).
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from analysis.compare import group_column
from src.charts import HIGHLIGHT, MUTED, PRIMARY, _wrap, add_caption
from src.config import MIN_N
from src.metrics import option_shares, split_options

# Sources in the order of the survey: source k is rated in KnowledgeAcc_k, KnowledgeTime_k, KnowledgeSource_k
SOURCES = [
    "Coworkers or teammates",
    "Manager or leadership",
    "Internal documentation (i.e. Design, product, or planning docs), wiki, or knowledge base",
    "Internal chat tools, such as Slack or Teams",
    "Project management or ticketing tools",
    "Code repositories or code comments",
    "Product, vendor, or API documentation",
    "Meeting notes or transcripts",
    "Customer, support, or sales information",
    "Past decisions or architecture records",
    "Stack Overflow",
    "Official docs",
    "Vendor forum",
]
SHORT = {
    SOURCES[2]: "Internal documentation or wiki",
    SOURCES[3]: "Internal chat (Slack, Teams)",
}
PEOPLE = {SOURCES[0], SOURCES[1]}
OUTSIDE = {SOURCES[6], SOURCES[10], SOURCES[11], SOURCES[12]}
KIND_COLORS = {"People": HIGHLIGHT, "Written, inside the company": PRIMARY, "Outside the company": MUTED}

REQUIREMENTS = {
    "Accurate": "KnowledgeAcc_",
    "Recent or dated": "KnowledgeTime_",
    "Can check where it came from": "KnowledgeSource_",
}
LEVELS = ["Very important", "Important", "Somewhat important", "Not very important", "Least important"]
IMPORTANT = {"Very important", "Important"}


def short(source: str) -> str:
    return SHORT.get(source, source)


def kind(source: str) -> str:
    if source in PEOPLE:
        return "People"
    if source in OUTSIDE:
        return "Outside the company"
    return "Written, inside the company"


def sources_used(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Share of the people who answered KnowledgeQ who use each source. Returns the table and n."""
    t = option_shares(df, "KnowledgeQ", multi=True)
    table = t.table[t.table["option"].isin(SOURCES)].copy()
    table["kind"] = table["option"].map(kind)
    return table.sort_values("count", ascending=False), t.n


def sources_chart(table: pd.DataFrame, n: int, title: str, caption_text: str) -> go.Figure:
    """Bars coloured by the kind of source: people, written inside the company, outside."""
    t = table.iloc[::-1]
    hidden = n < MIN_N
    fig = go.Figure()
    for k, color in KIND_COLORS.items():
        part = t[t["kind"] == k]
        vals = (part["share"] * 100).fillna(0)
        fig.add_bar(
            x=vals, y=[_wrap(short(o), 40) for o in part["option"]], orientation="h", name=k,
            marker_color=color, text=[("hidden" if hidden else f"{v:.1f} %") for v in vals],
            textposition="outside", cliponaxis=False, customdata=part["count"],
            hovertemplate="%{y}<br>%{x:.1f} % (%{customdata:,} people)<extra></extra>",
        )
    fig.update_layout(
        title=title, barmode="overlay",
        yaxis=dict(categoryorder="array", categoryarray=[_wrap(short(o), 40) for o in t["option"]],
                   automargin=True),
        xaxis=dict(title="% of respondents who answered (up to 5 sources each)", ticksuffix=" %"),
        legend=dict(orientation="h", y=1.02, x=0, yanchor="bottom"),
        height=40 * len(t) + 200,
    )
    return add_caption(fig, caption_text)


def _rating(df: pd.DataFrame, prefix: str, k: int) -> pd.Series:
    col = f"{prefix}{k}"
    return df[col].dropna() if col in df else pd.Series(dtype="object")


def requirements_table(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """For each source and requirement: share answering Important or Very important, and the n.

    Base of a cell: the people who use that source (picked it in KnowledgeQ) and rated it.
    """
    shares, ns = {}, {}
    for req, prefix in REQUIREMENTS.items():
        shares[req], ns[req] = {}, {}
        for k, source in enumerate(SOURCES, start=1):
            r = _rating(df, prefix, k)
            n = len(r)
            ns[req][short(source)] = n
            shares[req][short(source)] = r.isin(IMPORTANT).mean() if n >= MIN_N else float("nan")
    return pd.DataFrame(shares), pd.DataFrame(ns)


def rating_detail(df: pd.DataFrame, source: str) -> pd.DataFrame:
    """The five answers for one source and each requirement (to see more than the top two)."""
    k = SOURCES.index(source) + 1
    rows = []
    for req, prefix in REQUIREMENTS.items():
        r = _rating(df, prefix, k)
        n = len(r)
        counts = r.value_counts()
        for level in LEVELS:
            c = int(counts.get(level, 0))
            rows.append({"requirement": req, "level": level, "count": c, "n": n,
                         "share": c / n if n >= MIN_N else None})
    return pd.DataFrame(rows)


def rating_detail_chart(data: pd.DataFrame, title: str, caption_text: str) -> go.Figure:
    """One stacked bar per requirement, from Very important (dark) to Least important (light)."""
    colors = [PRIMARY, "#6E9BD1", "#B7CBE6", "#E3C2A6", HIGHLIGHT]
    reqs = list(REQUIREMENTS)[::-1]
    fig = go.Figure()
    for level, color in zip(LEVELS, colors):
        part = data[data["level"] == level].set_index("requirement").reindex(reqs)
        vals = [None if v is None or pd.isna(v) else v * 100 for v in part["share"]]
        fig.add_bar(
            x=vals, y=[f"{r} (n = {int(part.loc[r, 'n']):,})" for r in reqs], orientation="h",
            name=level, marker_color=color,
            text=[("" if v is None or v < 4 else f"{v:.0f} %") for v in vals], textposition="inside",
        )
    fig.update_layout(
        title=title, barmode="stack", xaxis=dict(title="% of the people who use this source", ticksuffix=" %",
                                                  range=[0, 100]),
        yaxis=dict(automargin=True), legend=dict(orientation="h", y=1.02, x=0, yanchor="bottom"),
        height=330,
    )
    return add_caption(fig, caption_text)


def sources_by_group(df: pd.DataFrame, by: str, top: int = 6) -> tuple[pd.DataFrame, pd.DataFrame, list[str], list[str]]:
    """Share of each group using each of the most used sources. Base: the group's KnowledgeQ answers."""
    table, _ = sources_used(df)
    cols = table["option"].head(top).tolist()
    groups, order = group_column(df, by)
    shares, ns = {}, {}
    for name in order:
        part = df[(groups == name) & df["KnowledgeQ"].notna()]
        n = len(part)
        picked = split_options(part["KnowledgeQ"])
        shares[name] = {short(c): (picked.map(lambda o, c=c: c in o).mean() if n >= MIN_N else float("nan"))
                        for c in cols}
        ns[name] = {short(c): n for c in cols}
    return (pd.DataFrame(shares).T, pd.DataFrame(ns).T, order, [short(c) for c in cols])
