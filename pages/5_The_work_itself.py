"""Axis 5, the work itself: is work actually better? Satisfaction, ease, and which tasks AI helps with."""
import streamlit as st

from analysis.compare import GROUPINGS, bar_by_group, group_column, heatmap, mean_by
from analysis.people import problems_chart
from analysis.work import CONTEXT_ORDER, TASKS, ease_and_difficulty, tasks_table
from src.charts import bar_shares
from src.metrics import caption, median_of, option_shares
from ui.common import AXES, footer, get_data, page_header, sidebar_filters, who


def remembered_select(label: str, options: list[str], key: str) -> str:
    """Selectbox that keeps its value when the reader changes page (same idea as the sidebar filters)."""
    saved = st.session_state.get(key, options[0])
    choice = st.selectbox(label, options, index=options.index(saved) if saved in options else 0)
    st.session_state[key] = choice
    return choice


df = get_data()
f, data = sidebar_filters(df)
_, title, question = AXES[4]
page_header(f"Axis {title}", question)

# Main chart: satisfaction by group
st.markdown(
    "Job satisfaction goes from 0 to 10. We show the average of each group, with its n, because the median "
    "is 7 or 8 for almost everybody and hides the differences."
)
by = remembered_select("Compare respondents by", ["AI use"] + [g for g in GROUPINGS if g != "AI use"], "ax5_group")
groups, order = group_column(data, by)
sat = mean_by(data, groups, order, "JobSat")
median, n_all = median_of(data, "JobSat")
mean_all = data["JobSat"].mean() if n_all >= 50 else None
st.plotly_chart(bar_by_group(
    sat["group"].tolist(), [None if v is None else v for v in sat["mean"]], sat["n"].tolist(),
    title=f"Average job satisfaction (0 to 10), by {by.lower()}",
    caption_text=caption(f"{who(f, 'JobSat')}; n of each group next to its bar", n_all),
    x_title="Average satisfaction (0 to 10)", percent=False, unit="/10",
    reference=None if mean_all is None else mean_all, reference_label="" if mean_all is None else f"all: {mean_all:.2f}",
), width="stretch")

# The link with our message: context found too late and satisfaction
st.subheader("Does the context problem go with lower satisfaction?")
link = mean_by(data, data["ContextFreq"], CONTEXT_ORDER, "JobSat")
st.plotly_chart(bar_by_group(
    link["group"].tolist(), link["mean"].tolist(), link["n"].tolist(),
    title="Average job satisfaction, by how often people find important context too late",
    caption_text=caption(f"{who(f, 'JobSat and ContextFreq')}; n of each group next to its bar", int(link["n"].sum())),
    x_title="Average satisfaction (0 to 10)", percent=False, unit="/10",
), width="stretch")
shown = link.dropna(subset=["mean"]).set_index("group")
if {"Rarely", "Very often"} <= set(shown.index):
    st.markdown(
        f"People who rarely find context too late give **{shown.loc['Rarely', 'mean']:.1f}/10**; "
        f"people who find it too late very often give **{shown.loc['Very often', 'mean']:.1f}/10**. "
        "It is a link, not a cause: unhappy people may also see their work more negatively."
    )

# What made the job easier or harder
st.subheader("What made the job easier, and harder")
pairs = ease_and_difficulty(data)
if not pairs.empty:
    st.plotly_chart(problems_chart(
        pairs, title="The one factor that made the job easier, and the one that made it harder (past 6 months)",
        caption_text=caption(f"{who(f, 'JobEase and JobDifficulty')}; one answer each; n in the legend",
                             int(pairs.groupby("group")["n"].first().max())),
        x_title="% of respondents who chose this factor (one answer per question)",
    ), width="stretch")
nothing = option_shares(data, "JobEase")
nt = nothing.table.set_index("option")["share"]
if not nothing.hidden and "Nothing has made my job easier in the past 6 months" in nt.index:
    st.caption(f"{nt['Nothing has made my job easier in the past 6 months']:.0%} say nothing made their job "
               "easier; they are not in the chart. AI is not in the list of these two questions.")

# Which tasks AI helps with
st.subheader("Which tasks AI helps with")
shares, ns = tasks_table(data)
st.plotly_chart(heatmap(
    TASKS, list(shares.columns), shares, ns,
    title="For each task: was AI useful, and did it change satisfaction?",
    caption_text=caption(f"{who(f, 'AIImpact and AISat', 'AI users')}; 'Not applicable' left out of "
                         "'AI was useful'; each cell has its own n (hover)", int(ns.max().max())),
), width="stretch")

# Complacency
with st.expander("Why satisfied people feel stuck (only people who gave 7 or 8)"):
    comp = option_shares(data, "JobSatComplacent")
    st.plotly_chart(bar_shares(
        comp, title="Main driver of feeling complacent at work",
        caption_text=caption(who(f, "JobSatComplacent", "only shown to people with a satisfaction of 7 or 8"),
                             comp.n),
        highlight=["AI automating the challenging parts of my job"],
    ), width="stretch")

st.subheader("What this shows and what it can't show")
st.markdown(
    "- It shows how satisfaction goes with AI use and with the context problem, and which tasks AI helps with.\n"
    "- Satisfaction depends on many things (pay, country, company) that we don't hold constant here.\n"
    "- The task ratings come only from AI users, who chose to use AI: they are likely to be more positive.\n"
    "- The respondents are volunteers, so these are shares of them and not of all developers."
)
footer()
