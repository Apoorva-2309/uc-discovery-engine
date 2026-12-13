import streamlit as st

from ui.findings_tab import render as render_findings
from ui.method_tab import render as render_method
from ui.test_engine import render as render_test

FOOTER = "Concept prototype for a product case study. Not affiliated with Urban Company."

# Black buttons with white text, grey cards, 12px corners. The theme file sets the same colours.
STYLE = """
<style>
[data-testid="stAppViewContainer"] {
  background-color: #FFFFFF;
  color: #111111;
}
[data-testid="stMain"] .stButton button {
  background-color: #111111;
  color: #FFFFFF;
  border: 1px solid #111111;
  border-radius: 12px;
}
[data-testid="stMain"] .stButton button:hover,
[data-testid="stMain"] .stButton button:focus {
  background-color: #333333;
  color: #FFFFFF;
  border-color: #333333;
}
</style>
"""

st.set_page_config(page_title="UC Discovery Engine", layout="wide")
st.markdown(STYLE, unsafe_allow_html=True)
st.html(
    """
    <script>
    const paintCards = () => {
      document.querySelectorAll('[data-testid="stVerticalBlock"]').forEach((el) => {
        const style = getComputedStyle(el);
        const bordered = style.borderTopStyle === "solid" && parseFloat(style.borderTopWidth) > 0;
        const next = bordered ? "rgb(245, 245, 245)" : "";
        if (el.style.backgroundColor !== next) {
          el.style.backgroundColor = bordered ? "#F5F5F5" : "";
        }
      });
    };
    paintCards();
    new MutationObserver(paintCards).observe(document.body, {childList: true, subtree: true});
    </script>
    """,
    unsafe_allow_javascript=True,
)

st.title("UC Discovery Engine")
st.markdown(
    "An AI that reads customer feedback and shows which step of booking again it affects."
)

tab_test, tab_found, tab_how = st.tabs(
    ["Test the engine", "What it found", "How it works"]
)

with tab_test:
    render_test()
    st.caption(FOOTER)

with tab_found:
    render_findings()
    st.caption(FOOTER)

with tab_how:
    render_method()
    st.caption(FOOTER)
