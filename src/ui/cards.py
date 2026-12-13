"""Result card shared by saved examples and live labels."""

import html

import streamlit as st

from engine.codebook import FIX, REPEAT, STAGE, STEP, THEMES, TRIGGER, TURNED_TO, validate
from engine.opportunity import map as opportunity_for
from engine.opportunity import opportunity_phrase

STEPS = (
    ("NEED", "Need"),
    ("RECALL", "Recall"),
    ("CHOOSE", "Choose"),
    ("BOOK", "Book"),
    ("DELIVER", "Deliver"),
    ("AFTER", "After"),
)

SOURCE_LABELS = {
    "ai": "Labelled by AI",
    "rule-based": "Rule-based labels",
    "saved": "Saved label",
}


def shorten(text, limit=200):
    text = "" if text is None else str(text).strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def saved_result(example):
    """Card fields from a saved example. Does not call the model."""
    labels = validate(example.get("labels"))
    text = example.get("text") or ""
    labels["text"] = text
    labels["source"] = "saved"
    labels["opportunity"] = opportunity_for(labels, text)
    return labels


def _quote_html(text):
    shown = html.escape(shorten(text)).replace("\n", "<br>")
    return (
        '<blockquote style="margin:0.2rem 0 0.8rem;padding:0.15rem 0 0.15rem 0.85rem;'
        'border-left:4px solid #111111;color:#111111;font-size:16px;">'
        f"{shown}</blockquote>"
    )


def _box(name, selected):
    if selected:
        style = (
            "display:inline-block;padding:6px 12px;background:#111111;color:#ffffff;"
            "font-weight:700;border:2px solid #111111;border-radius:12px;"
        )
    else:
        style = (
            "display:inline-block;padding:6px 12px;background:#ffffff;color:#111111;"
            "font-weight:600;border:2px solid #111111;border-radius:12px;"
        )
    return f'<span style="{style}">{html.escape(name)}</span>'


def _strip_html(step):
    parts = []
    for index, (code, name) in enumerate(STEPS):
        if index:
            parts.append('<span style="color:#111111;font-weight:600;">·</span>')
        parts.append(_box(name, code == step))
    return (
        '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;">'
        + "".join(parts)
        + "</div>"
    )


def _chip(name):
    return (
        '<span style="display:inline-block;margin:0 6px 6px 0;padding:2px 10px;'
        "border:1px solid #111111;border-radius:12px;background:#ffffff;color:#111111;"
        f'font-size:16px;">{html.escape(name)}</span>'
    )


def _turned_to(codes):
    if not codes:
        return "Not stated"
    return ", ".join(TURNED_TO.get(code, code) for code in codes)


def render_card(result):
    """Draw one bordered result card."""
    with st.container(border=True):
        st.markdown(_quote_html(result.get("text")), unsafe_allow_html=True)
        reason = (result.get("reason") or "").strip() or "No reason stated"
        st.subheader(reason)

        step = result.get("step") or "NONE"
        if step == "NONE":
            st.markdown("**Not linked to booking again**")
        st.markdown(_strip_html(step), unsafe_allow_html=True)

        stage = STAGE.get(result.get("stage"), "Unclear")
        trigger = TRIGGER.get(result.get("trigger"), "Not stated")
        repeat = REPEAT.get(result.get("repeat"), "Nothing stated")
        fix = FIX.get(result.get("fix"), "No issue stated")
        st.markdown(
            " · ".join(
                [
                    f"**Journey stage:** {stage}",
                    f"**Trigger:** {trigger}",
                    f"**Turned to:** {_turned_to(result.get('turned_to') or [])}",
                    f"**Repeat signal:** {repeat}",
                    f"**Fixable from the customer side:** {fix}",
                ]
            )
        )

        themes = result.get("themes") or ["unclear"]
        chips = "".join(_chip(THEMES.get(theme, theme)) for theme in themes)
        st.markdown(chips, unsafe_allow_html=True)

        st.markdown(f"**{opportunity_phrase(result.get('opportunity'))}**")
        st.caption(SOURCE_LABELS.get(result.get("source"), "Rule-based labels"))


def codebook_help():
    """Plain-English codebook for the expander."""
    groups = (
        ("Journey stage", STAGE),
        ("Step of booking again", STEP),
        ("Trigger", TRIGGER),
        ("Turned to", TURNED_TO),
        ("Repeat signal", REPEAT),
        ("Themes", THEMES),
        ("Fixable from the customer side", FIX),
    )
    for title, table in groups:
        lines = " · ".join(table.values())
        st.markdown(f"**{title}.** {lines}")
