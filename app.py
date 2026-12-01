"""Entry point and main dashboard (the message for the sponsor, the DINUM). Run with: streamlit run app.py"""
import pandas as pd
import streamlit as st

from analysis.dashboard import kpi_values, message_check, where_people_look
from src.charts import bar_shares
from src.config import KPIS, MESSAGE, MESSAGE_DETAIL
from src.metrics import caption, format_share
from ui.common import AXES, footer, get_data, kpi_tile, sidebar_filters, who


def main_dashboard() -> None:
    df = get_data()
    f, data = sidebar_filters(df)

    st.caption("Stack Overflow Developer Survey 2026 | Sponsor: DINUM")
    st.title(MESSAGE)
    st.markdown(f"#### {MESSAGE_DETAIL}")

    # Four numbers, each with its own base (docs/02_framing.md, section 5)
    cols = st.columns(len(KPIS))
    for col, (kpi, share) in zip(cols, kpi_values(data)):
        with col:
            kpi_tile(kpi.label, share, who(f, kpi.column, kpi.base_note), kpi.definition)

    # Where people look for answers
    table = where_people_look(data)
    fig = bar_shares(
        table,
        title="Where respondents look first when they need an answer (top 3)",
        caption_text=caption(who(f, "Answers"), table.n),
        highlight=["Ask an AI agent"],
    )
    st.plotly_chart(fig, width="stretch")

    # Test of our own message (docs/02_framing.md, section 2)
    st.subheader("Does the data go against our message?")
    st.markdown(
        "Two questions were seen by AI users and by people who don't use AI. "
        "If AI users find important context too late as often as the others, or more often, "
        "AI did not remove the problem."
    )
    results = message_check(data)
    rows = []
    for r in results:
        rows.append({
            "Group": r.group,
            "Find context too late (often or very often)": format_share(r.context_late),
            "n (ContextFreq)": r.context_late.n,
            "Median hours per week looking for information":
                "hidden (n < 50)" if r.hours_median is None else f"{r.hours_median:g} h",
            "n (KnowledgeA)": r.hours_n,
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

    users, non_users = results
    if users.context_late.share is not None and non_users.context_late.share is not None:
        gap = (users.context_late.share - non_users.context_late.share) * 100
        direction = "more" if gap >= 0 else "less"
        st.markdown(
            f"AI users say it happens **{abs(gap):.1f} points {direction}** often than non-users. "
            "This is a link between answers, not a proof that AI causes it."
        )
    st.caption(
        "AI users and non-users also differ in role, experience and how far they went in the survey, "
        "so the gap can't be read as the effect of AI."
    )
    st.caption(caption(f"{who(f, 'AISelect and ContextFreq')}; n of each group in the table",
                       sum(r.context_late.n for r in results)))

    # Links to the five axes
    st.subheader("Go deeper: the five axes")
    for path, title, question in AXES:
        st.page_link(path, label=f"{title}: {question}")

    footer()


st.set_page_config(page_title="Knowledge at work in the AI era", layout="wide")
navigation = st.navigation(
    [st.Page(main_dashboard, title="Main dashboard", default=True)]
    + [st.Page(path, title=title) for path, title, _ in AXES]
)
navigation.run()
