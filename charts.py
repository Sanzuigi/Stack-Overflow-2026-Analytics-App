"""Reusable Plotly charts with the same look on every page. No Streamlit in here.

Every chart takes the population caption and prints it under the plot,
so a figure exported on its own still says who, which year and how many respondents.
"""
from __future__ import annotations

import textwrap

import plotly.graph_objects as go

from src.metrics import MIN_N, ShareTable

PRIMARY = "#2F6DB5"
HIGHLIGHT = "#E07A2E"
MUTED = "#9AA5B1"


def _wrap(label: str, width: int = 45) -> str:
    return "<br>".join(textwrap.wrap(str(label), width)) or str(label)


def add_caption(fig: go.Figure, text: str) -> go.Figure:
    """Print the population caption under the chart, below the axis title."""
    wrapped = _wrap(text, 110)
    lines = wrapped.count("<br>") + 1
    fig.add_annotation(
        text=wrapped, xref="paper", yref="paper", x=0, y=0, yshift=-62,
        xanchor="left", yanchor="top", showarrow=False, align="left",
        font=dict(size=11, color=MUTED),
    )
    fig.update_layout(margin=dict(b=75 + 16 * lines))
    return fig


def bar_shares(
    st_table: ShareTable,
    title: str,
    caption_text: str,
    highlight: list[str] | None = None,
    top: int | None = None,
) -> go.Figure:
    """Horizontal bars, one per answer, largest at the top. Highlighted answers get another colour."""
    t = st_table.table.sort_values("count", ascending=False)
    if top:
        t = t.head(top)
    t = t.iloc[::-1]  # plotly draws the first row at the bottom
    highlight = set(highlight or [])
    colors = [HIGHLIGHT if o in highlight else PRIMARY for o in t["option"]]
    if st_table.hidden:
        colors = [MUTED] * len(t)

    values = (t["share"] * 100).fillna(0)
    labels = [f"{v:.1f} %" if not st_table.hidden else f"n < {MIN_N}" for v in values]
    fig = go.Figure(go.Bar(
        x=values, y=[_wrap(o) for o in t["option"]], orientation="h",
        marker_color=colors, text=labels, textposition="outside", cliponaxis=False,
        customdata=t["count"], hovertemplate="%{y}<br>%{x:.1f} % (%{customdata:,} people)<extra></extra>",
    ))
    note = " (several answers possible: shares can add up to more than 100 %)" if st_table.multi else ""
    fig.update_layout(
        title=title,
        xaxis=dict(title="% of respondents who answered" + note, ticksuffix=" %", rangemode="tozero"),
        yaxis=dict(automargin=True),
        height=max(280, 46 * len(t) + 140),
        showlegend=False,
    )
    return add_caption(fig, caption_text)


def grouped_bars(
    data,
    x: str,
    y: str,
    group: str,
    title: str,
    caption_text: str,
    y_title: str,
    percent: bool = True,
) -> go.Figure:
    """Vertical bars of y for each x, one colour per group. Rows with a missing y are left empty."""
    fig = go.Figure()
    palette = [PRIMARY, HIGHLIGHT, MUTED]
    for i, (name, part) in enumerate(data.groupby(group, sort=False)):
        vals = part[y] * (100 if percent else 1)
        fig.add_bar(
            x=part[x], y=vals, name=str(name), marker_color=palette[i % len(palette)],
            text=[("" if v != v else (f"{v:.1f} %" if percent else f"{v:g}")) for v in vals],
            textposition="outside", cliponaxis=False,
        )
    fig.update_layout(
        title=title, barmode="group", yaxis=dict(title=y_title, ticksuffix=" %" if percent else "", rangemode="tozero"),
        legend=dict(orientation="h", y=1.02, x=1, xanchor="right", yanchor="bottom"), height=380,
    )
    return add_caption(fig, caption_text)
