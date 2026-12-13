"""Test tab: saved examples and a paste box. The model runs only after Label it."""

import streamlit as st

from ai.settings import ai_status_label
from engine.findings import load_examples
from engine.labeler import label
from ui.cards import codebook_help, render_card, saved_result

INTRO = (
    "Paste real customer comments (reviews, posts, complaints). The engine "
    "labels each one with the same codebook used on 763 public records. Nothing is saved."
)


def comments_from_paste(raw):
    """Non-empty lines, capped at 10. The flag is true when more were pasted."""
    lines = []
    for line in (raw or "").splitlines():
        text = line.strip()
        if text:
            lines.append(text)
    return lines[:10], len(lines) > 10


def render():
    st.markdown(ai_status_label())
    st.markdown(INTRO)

    st.markdown("**Try an example**")
    examples = load_examples()
    columns = st.columns(3)
    for index, example in enumerate(examples):
        label_text = example.get("name") or example.get("id")
        if columns[index % 3].button(
            label_text, key=f"example-{example.get('id', index)}", type="primary"
        ):
            st.session_state["example_result"] = saved_result(example)

    if st.session_state.get("example_result"):
        render_card(st.session_state["example_result"])

    raw = st.text_area(
        "Paste 1–10 comments, one per line (any language)",
        height=160,
        key="paste_comments",
    )
    if st.button("Label it", type="primary"):
        chosen, truncated = comments_from_paste(raw)
        st.session_state["label_truncated"] = truncated
        if not chosen:
            st.session_state["label_results"] = []
            st.caption("Paste at least one comment.")
        else:
            with st.spinner("Labelling…"):
                st.session_state["label_results"] = label(chosen)

    if st.session_state.get("label_truncated"):
        st.caption("Only the first 10 comments were labelled.")

    for result in st.session_state.get("label_results") or []:
        render_card(result)

    with st.expander("What do these labels mean?"):
        codebook_help()
