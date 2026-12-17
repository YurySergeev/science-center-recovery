"""Association rules: if-then rules from pre-pandemic traits to recovery patterns, filtered by the visitor."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import streamlit as st                                    # noqa: E402
from app import data                                      # noqa: E402
from app.labels import PATTERNS                           # noqa: E402

st.set_page_config(page_title="Association rules", layout="wide")
st.title("Association rules")
st.markdown("Rules of the form *if an organization has these traits, then it tends to follow this pattern*, found "
            "with the Apriori algorithm on traits cut into thirds. Move the filters to see which rules hold.")

ru = data.load("rules")
c1, c2, c3, c4 = st.columns(4)
min_n = c1.slider("Matches, at least", 5, 30, 5,
                  help="Organizations that have the traits and follow the pattern")
min_conf = c2.slider("Confidence, at least", 0.0, 1.0, 0.0, 0.05)
min_lift = c3.slider("Lift, at least", 1.2, 3.0, 1.2, 0.1)
max_p = c4.select_slider("p-value below", options=[0.001, 0.01, 0.05, 0.1, 1.0], value=0.05)
pattern = st.radio("Rules that point to", ["All patterns", *PATTERNS], horizontal=True)

table = data.rules_table(min_n, min_conf, min_lift, max_p, pattern)
counts = ru["rule_counts"]
st.metric("Rules that pass", len(table))
st.caption(f"For scale: with p below 0.05 the real patterns give {counts['p_below_0.05']} rules, and patterns "
           f"shuffled at random give about {counts['shuffled_p_below_0.05']:.0f}. The set as a whole is more than "
           "chance, but any single rule may be luck.")
st.dataframe(table.style.format({"Confidence": "{:.0%}", "Lift": "{:.2f}", "Pattern overall": "{:.0%}",
                                 "p": lambda v: "<0.001" if v < 0.001 else f"{v:.3f}", "Found again": "{:.0%}"}),
             hide_index=True)

with st.expander("How to read this"):
    st.markdown("""
- **Matches:** organizations with both the traits and the pattern, out of those with the traits.
- **Confidence:** the share of organizations with the traits that follow the pattern.
- **Lift:** confidence divided by the pattern's overall share. Above 1 means more likely than usual.
- **p:** one-sided Fisher exact test, the chance of this many matches if the traits had nothing to do with the
  pattern. Not corrected for testing many rules.
- **Found again:** share of 200 bootstrap samples in which the rule passes again (support, lift and p below 0.05).
- Every rule covers at least 4% of the organizations on both sides (6 of 145), has a lift of at least 1.2 and at
  most two traits.
""")
