"""Recovery patterns: pick a clustering setting and see the groups it gives."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import streamlit as st                                    # noqa: E402
from app import charts, data                              # noqa: E402
from app.labels import DISTANCES                          # noqa: E402

st.set_page_config(page_title="Recovery patterns", layout="wide")
st.title("Recovery patterns")
st.markdown("Each organization's attendance index from FY19 to FY25 is a curve, and k-means puts similar curves in "
            "one group. Change how it measures similarity and how many groups it makes.")

pat = data.load("patterns")
c1, c2, c3 = st.columns(3)
distance = c1.radio("Distance between curves", pat["distances"], format_func=DISTANCES.get)
K = c2.select_slider("Number of groups (K)", options=pat["K"], value=3)
cap = c3.toggle("Count an index above 2.0 as 2.0", value=True)

s = data.pattern_setting(distance, K, cap)
if s is None:
    st.info("This combination wasn't computed.")
    st.stop()

m1, m2, m3 = st.columns(3)
m1.metric("Groups found", len(s["groups"]))
m2.metric("Silhouette", "-" if s["silhouette"] is None else f"{s['silhouette']:.2f}")
m3.metric("Agreement with the final patterns (ARI)", f"{s['ari_with_final']:.2f}")
st.plotly_chart(charts.median_curves(pat["years"], [(g["label"], g["curve"]) for g in s["groups"]]))
hidden = [g for g in s["groups"] if g["curve"].get("suppressed")]
if hidden:
    st.caption("Not drawn (fewer than 5 organizations): "
               + ", ".join(f"{g['label']} ({g['n']})" for g in hidden) + ".")
st.dataframe(data.composition_table(s), hide_index=True)
st.caption("Groups are named by their FY23-25 level, as in the report: 1.3 and up Grew, 0.9 to 1.3 Recovered, "
           "under 0.9 Still below, with letters when two groups share a name. 'From ...' shows where the members sit "
           "in the final three patterns (DTW, K = 3, cap on).")

with st.expander("How to read this"):
    st.markdown("""
- **DTW** (dynamic time warping) lets a curve shift by up to one year before two curves are compared, so a
  center that reopened a year late can still match one that reopened on time. **Plain** compares year by year.
- **Silhouette** (-1 to 1): how much closer each organization is to its own group than to the next one. Higher
  means better separated groups.
- **ARI** (adjusted Rand index): how much the grouping agrees with the final three patterns. 1 = the same,
  0 = no more than chance.
- **The cap:** a few organizations grew to 4-6 times their pre-pandemic attendance. Without the cap they take a
  group of their own at almost every K.
- Each setting is a vote over 10 k-means runs with different random starts. Lines are medians with the middle half
  shaded.
""")
