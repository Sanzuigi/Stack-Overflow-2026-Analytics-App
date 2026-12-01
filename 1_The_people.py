"""Axis 1, the people: who struggles most to find the knowledge they need?"""
import pandas as pd
import streamlit as st

from analysis.compare import GROUPINGS, bar_by_group
from analysis.people import (compare_groups, late_by_experience_and_ai, late_share, problems_by_frequency,
                             problems_chart)
from src.charts import grouped_bars
from src.metrics import caption, format_share
from ui.common import AXES, footer, get_data, page_header, sidebar_filters, who


def remembered_select(label: str, options: list[str], key: str) -> str:
    """Selectbox that keeps its value when the reader changes page (same idea as the sidebar filters)."""
    saved = st.session_state.get(key, options[0])
    choice = st.selectbox(label, options, index=options.index(saved) if saved in options else 0)
    st.session_state[key] = choice
    return choice


df = get_data()
f, data = sidebar_filters(df)
_, title, question = AXES[0]
page_header(f"Axis {title}", question)

st.markdown(
    "We measure the struggle with two questions that AI users and non-users both saw: how often people find "
    "important context only after they started or finished a task, and how many hours a week they spend "
    "looking for information."
)

by = remembered_select("Compare respondents by", GROUPINGS, "ax1_group")
groups = compare_groups(data, by)
overall = late_share(data)

# Main chart: who finds context too late
fig = bar_by_group(
    groups["group"].tolist(), groups["late_share"].tolist(), groups["late_n"].tolist(),
    title=f"Share who find important context too late, by {by.lower()}",
    caption_text=caption(f"{who(f, 'ContextFreq')}; n of each group next to its bar", overall.n,
                         note='"Often" or "Very often"'),
    x_title="% who find context too late often or very often",
    reference=overall.share, reference_label=f"all: {format_share(overall)}",
)
st.plotly_chart(fig, width="stretch")

shown = groups.dropna(subset=["late_share"])
if len(shown) >= 2:
    hi = shown.loc[shown["late_share"].idxmax()]
    lo = shown.loc[shown["late_share"].idxmin()]
    st.markdown(
        f"**{hi['group']}** say it the most ({hi['late_share']:.1%}, n = {hi['late_n']:,}) and "
        f"**{lo['group']}** the least ({lo['late_share']:.1%}, n = {lo['late_n']:,}), "
        f"a gap of {(hi['late_share'] - lo['late_share']) * 100:.1f} points."
    )

# Second chart: hours spent looking for information
fig = bar_by_group(
    groups["group"].tolist(), groups["hours_median"].tolist(), groups["hours_n"].tolist(),
    title=f"Median hours per week spent looking for information, by {by.lower()}",
    caption_text=caption(f"{who(f, 'KnowledgeA')}; n of each group next to its bar",
                         int(groups["hours_n"].sum()), note="answers over 168 h removed"),
    x_title="Median hours per week", percent=False, unit=" h",
)
st.plotly_chart(fig, width="stretch")
st.caption("Most people answer a round number (5, 8, 10 hours), so the medians move by whole hours and "
           "small differences between groups are not visible here.")

# Check 1: who answered (coverage), like in our briefs
with st.expander("Check: did every group answer the question as much?"):
    st.markdown(
        f"ContextFreq was not shown to everybody: only {overall.n:,} of the {len(data):,} respondents "
        "shown here answered it. "
        "If a group answered a lot less, its share is based on a smaller and maybe different part of it."
    )
    table = groups[["group", "respondents", "answered ContextFreq", "coverage"]].copy()
    table["coverage"] = table["coverage"].map(lambda v: "" if pd.isna(v) else f"{v:.0%}")
    st.dataframe(table, hide_index=True, width="stretch")

# Check 2: does the AI users gap hold inside each experience group?
st.subheader("Is it only a question of experience?")
st.markdown(
    "On the dashboard, AI users say they find context too late more often than non-users. "
    "AI users and non-users don't have the same experience, so we look at the gap inside each experience group."
)
strat = late_by_experience_and_ai(data)
fig = grouped_bars(
    strat, x="experience", y="share", group="group",
    title="Share who find context too late, AI users and non-users, by coding experience",
    caption_text=caption(f"{who(f, 'AISelect and ContextFreq')}; groups under 50 are left empty",
                         int(strat["n"].sum())),
    y_title="% often or very often",
)
st.plotly_chart(fig, width="stretch")
with st.expander("n of each bar"):
    st.dataframe(strat.pivot(index="experience", columns="group", values="n").reindex(strat["experience"].unique()),
                 width="stretch")

# What makes it hard
st.subheader("What makes it hard to get the context?")
problems = problems_by_frequency(data)
if not problems.empty:
    fig = problems_chart(
        problems,
        title="Problems chosen by people who find context too late often, and by people who rarely do",
        caption_text=caption(f"{who(f, 'ContextFreq and ContextProblems')}; n of each group in the legend",
                             int(problems.groupby("group")["n"].first().sum())),
    )
    st.plotly_chart(fig, width="stretch")

st.subheader("What this shows and what it can't show")
st.markdown(
    "- It shows which groups of respondents **say** they find context too late more often, and what they say gets in the way.\n"
    "- It can't show a cause: a group can struggle more because of its job, its company or its country, not because of the trait we compare.\n"
    "- Students and juniors answered ContextFreq a lot less than seniors (see the check above), so their shares rest on fewer people.\n"
    "- The respondents are volunteers, so these are shares of them and not of all developers."
)
footer()
