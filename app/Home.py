"""Overview page of the public sandbox.  Run:  streamlit run app/Home.py

Every number comes from results/*.json, exported from the private project. Nothing is fitted here."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import streamlit as st                                    # noqa: E402
from app import charts, data                              # noqa: E402
from app.labels import FIELD, WRITEUP, fy                 # noqa: E402

st.set_page_config(page_title="Science center recovery: sandbox", layout="wide")
st.title("How science centers came back from COVID")
st.markdown("A sandbox for a data-mining project on the ASTC Annual Statistics surveys of 2017-2025. "
            f"[Read the write-up]({WRITEUP}).")

ov = data.load("overview")
h, years = ov["headline"], ov["years"]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Surveys", h["surveys"])
c2.metric("Organizations linked across years", h["organizations_linked"])
c3.metric("With a full FY19-25 curve", h["organizations_grouped"])
c4.metric("Recovery patterns", h["patterns"])

left, right = st.columns(2)
with left:
    st.subheader("The field as a whole")
    st.plotly_chart(charts.median_curves(years, [(FIELD, ov["field"])]))
    field = ov["field"]
    st.caption(f"Median attendance index of the {field['n']} organizations each year, middle half shaded. 1.0 is an "
               f"organization's own FY17-19 average. Only reported values count, so {fy(years[-1])} rests on "
               f"{field['n_year'][-1]} organizations.")
with right:
    st.subheader("Three recovery patterns")
    st.plotly_chart(charts.median_curves(years, [(p["label"], p) for p in ov["patterns"]], band=False))
    st.caption("Median curve of each pattern, with how many organizations follow it. An index above 2.0 counts "
               "as 2.0 here. The patterns differ in how far attendance came back, not in when.")

st.subheader("What you can try")
st.markdown("""
- **Recovery patterns:** change the distance, the number of groups and the cap, and see which groups come out.
- **What predicts recovery:** pick a model and leave out a group of traits, and see how well it still predicts
  the pattern.
- **Association rules:** filter the if-then rules by size, strength and p-value.
- **Forecasting:** compare five forecasting models on years that are already known.
""")
st.caption("Every result was computed ahead of time from the survey data, which is not part of this site. Groups "
           "of fewer than 5 organizations show their size only, and curves are medians, so no single "
           "organization can be read back out.")

with st.expander("How this was made"):
    st.markdown("""
- **Data:** the Association of Science and Technology Centers (ASTC) Annual Statistics surveys of 2017-2025,
  used with permission. Survey rows were linked across years into one record per organization.
- **Attendance index:** attendance in a year divided by the organization's FY17-19 average (1.0 = back to the
  pre-pandemic level).
- **Who is included:** organizations with that average, at least 5 of the 7 years FY19-25, and a year in FY23-25.
- **Patterns:** k-means on the FY19-25 curves with dynamic time warping, 3 groups, and a vote over 10 random starts.
""")
