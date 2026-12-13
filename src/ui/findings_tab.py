"""What it found: every number comes from data/findings.json."""

import altair as alt
import pandas as pd
import streamlit as st

from engine.findings import load_findings

# Greys, dark to light. The legend words carry the same meaning as the shade.
FIX_COLOURS = ["#111111", "#595959", "#A3A3A3", "#E6E6E6"]


@st.cache_data
def _cached_findings():
    return load_findings()


def _blank(value):
    if value is None:
        return "—"
    return value


def _step_chart(findings):
    fixability = findings["fixability"]
    labels = [item["label"] for item in fixability]
    rows = []
    for step in findings["steps"]:
        for index, item in enumerate(fixability):
            rows.append(
                {
                    "step": step["label"],
                    "fixability": item["label"],
                    "order": index,
                    "records": step[item["key"]],
                }
            )
    frame = pd.DataFrame(rows)
    step_order = [step["label"] for step in findings["steps"]]
    bars = (
        alt.Chart(frame)
        .mark_bar(stroke="#111111", strokeWidth=1)
        .encode(
            y=alt.Y("step:N", sort=step_order, title=None),
            x=alt.X("records:Q", stack="zero", title="Records"),
            color=alt.Color(
                "fixability:N",
                title=None,
                sort=labels,
                scale=alt.Scale(domain=labels, range=FIX_COLOURS),
                legend=alt.Legend(orient="bottom", labelLimit=0, columns=2),
            ),
            order=alt.Order("order:Q"),
            tooltip=["step", "fixability", "records"],
        )
    )
    numbers = (
        alt.Chart(frame)
        .transform_filter(alt.datum.records >= 8)
        .mark_text(baseline="middle", fontSize=13)
        .encode(
            y=alt.Y("step:N", sort=step_order),
            x=alt.X("records:Q", stack="center"),
            order=alt.Order("order:Q"),
            text="records:Q",
            color=alt.condition(
                alt.datum.order <= 1,
                alt.value("#FFFFFF"),
                alt.value("#111111"),
            ),
        )
    )
    return (bars + numbers).properties(height=280)


def _share_chart(rows, category, value, value_title, text_field):
    frame = pd.DataFrame(rows)
    bars = (
        alt.Chart(frame)
        .mark_bar(color="#111111")
        .encode(
            y=alt.Y(f"{category}:N", sort=None, title=None),
            x=alt.X(f"{value}:Q", title=value_title),
            tooltip=[category, value],
        )
    )
    labels = (
        alt.Chart(frame)
        .mark_text(align="left", dx=4, color="#111111")
        .encode(
            y=alt.Y(f"{category}:N", sort=None),
            x=alt.X(f"{value}:Q"),
            text=text_field,
        )
    )
    return (bars + labels).properties(height=max(220, 28 * len(rows)))


def render():
    findings = _cached_findings()

    columns = st.columns(4)
    for column, tile in zip(columns, findings["tiles"]):
        column.metric(tile["label"], f"{tile['value']:,}")

    st.subheader("Where it breaks")
    st.altair_chart(_step_chart(findings), width="stretch")
    legend = " · ".join(item["label"] for item in findings["fixability"])
    st.caption(f"Each bar splits into {legend}. The number on a segment is the record count.")
    st.markdown(findings["step_note"])

    st.subheader("Opportunities")
    opportunity_rows = []
    for row in findings["opportunities"]:
        opportunity_rows.append(
            {
                "Name": row["name"],
                "Brief": row["brief"],
                "Records": _blank(row["records"]),
                "Reach": _blank(row["reach"]),
                "Link to booking again": _blank(row["link_to_booking_again"]),
                "Fixable in the brief": _blank(row["fixable_in_the_brief"]),
                "Evidence": _blank(row["evidence"]),
                "Applies when nothing went wrong": _blank(row["applies_when_nothing_went_wrong"]),
                "Total /25": _blank(row["total"]),
            }
        )
    st.dataframe(pd.DataFrame(opportunity_rows), width="stretch", hide_index=True)

    complaints, turned = st.columns(2)
    with complaints:
        st.subheader("Top complaints")
        st.caption(f"Share of {findings['negative_records']} negative records. A record can carry more than one theme.")
        complaint_rows = [
            {"theme": row["theme"], "share": row["share"], "text": f"{row['share']}%"}
            for row in findings["top_complaints"]
        ]
        st.altair_chart(
            _share_chart(complaint_rows, "theme", "share", "Share of negative records (%)", "text"),
            width="stretch",
        )
    with turned:
        st.subheader("Who they turned to instead")
        turned_rows = [
            {"who": row["label"], "count": row["count"], "text": str(row["count"])}
            for row in findings["turned_to"]
        ]
        st.altair_chart(
            _share_chart(turned_rows, "who", "count", "Records", "text"),
            width="stretch",
        )

    st.subheader("By category")
    category_rows = []
    for row in findings["categories"]:
        category_rows.append(
            {
                "Category": row["category"],
                "Records": row["records"],
                "Say they return": f"{row['say_they_return']} ({row['say_they_return_pct']}%)",
                "Negative %": f"{row['negative_pct']}%",
            }
        )
    st.dataframe(pd.DataFrame(category_rows), width="stretch", hide_index=True)

    st.subheader("Bias checks")
    bias_columns = st.columns(len(findings["bias"]["negative_share"]))
    for column, item in zip(bias_columns, findings["bias"]["negative_share"]):
        column.metric(item["label"], f"{item['percent']}%")
    st.markdown(findings["bias"]["note"])

    st.subheader("What the survey of 60 households adds")
    for line in findings["survey"]:
        st.markdown(f"- {line}")
