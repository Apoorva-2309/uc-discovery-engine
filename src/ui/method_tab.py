"""How it works. Reads the study file and does not call the model."""

import streamlit as st

from engine.findings import load_findings

EVIDENCE_LOG = "https://claude.ai/artifact/76s3Jug2RGbyPm9ZFtQSXP"
AGREEMENT_LINE = (
    "Themes are reliable. Fixable is generous, so it's read as an upper bound. "
    "Step and turned to always get a human check."
)
GAP_LINE = (
    "Silent customers who drift away leave no review, so a survey of 60 households "
    "and 8 interviews fill that gap."
)


def _steps(findings):
    totals = findings["totals"]
    checked = findings["golden_set"][0]["of"]
    return [
        (
            "Collect",
            f"{totals['collected']} public records from {totals['platforms']} platforms, "
            "by hand; no logged-in pages.",
        ),
        ("Label", "every record tagged with one fixed codebook."),
        ("Link to the metric", "each record placed on a step of booking again."),
        ("Rank opportunities", "5 criteria, 1–5 each, out of 25."),
        ("Check biases", "re-run without complaint sites and on app stores only."),
        ("Validate", f"{checked} records labelled by hand and compared."),
    ]


def render():
    findings = load_findings()

    st.subheader("Six steps")
    steps = _steps(findings)
    for row_start in (0, 3):
        columns = st.columns(3)
        for offset, column in enumerate(columns):
            number = row_start + offset + 1
            title, body = steps[row_start + offset]
            with column:
                with st.container(border=True):
                    st.markdown(f"**{number}. {title}**")
                    st.markdown(body)

    st.subheader("How well the AI agrees with a human")
    golden = findings["golden_set"]
    st.table(
        {
            "Field": [row["field"] for row in golden],
            "Agreement": [f"{row['agreed']}/{row['of']}" for row in golden],
        }
    )
    st.markdown(AGREEMENT_LINE)

    st.subheader("What the AI got wrong and how it was fixed")
    for index, item in enumerate(findings["corrections"], start=1):
        st.markdown(f"**{index}.** {item['wrong']}")
        st.markdown(f"Fixed: {item['fix']}")

    st.subheader("What it can't see")
    st.markdown(GAP_LINE)

    st.markdown(
        f"[Full method, golden set and corrections: AI Evidence Log]({EVIDENCE_LOG})"
    )
