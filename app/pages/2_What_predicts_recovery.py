"""What predicts recovery: model scores with a trait group left out, and how each trait splits across patterns."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import streamlit as st                                    # noqa: E402
from app import charts, data                              # noqa: E402
from app.labels import MODELS, TRAITS                     # noqa: E402

st.set_page_config(page_title="What predicts recovery", layout="wide")
st.title("What predicts recovery")
st.markdown("Can an organization's pre-pandemic traits predict its recovery pattern? Pick a model and leave out a "
            "group of traits to see how much the prediction depends on it.")

pr, tm = data.load("predict"), data.load("trait_mix")
c1, c2 = st.columns(2)
model = c1.selectbox("Model", pr["models"], index=pr["models"].index("LightGBM"), format_func=MODELS.get)
left_out = c2.selectbox("Leave out", pr["left_out"], format_func=TRAITS.get)
run = data.predict_run(model, left_out)
if run is None:
    st.info("This combination wasn't computed.")
    st.stop()

ref = pr["reference"]
rows = [("Always Recovered", ref["always Recovered"], "reference"),
        ("Guess by pattern shares", ref["chance"], "reference")]
rows += [(MODELS[m], data.predict_run(m, left_out), "chosen" if m == model else "model")
         for m in pr["models"] if data.predict_run(m, left_out) is not None]
st.plotly_chart(charts.scores_bar(rows))
full = data.predict_run(model, "none")
note = ("" if left_out == "none" else
        f" Without {TRAITS[left_out]}, {MODELS[model]} scores {run['macro_f1']:.2f}, "
        f"{run['macro_f1'] - full['macro_f1']:+.2f} against all traits.")
st.caption("Macro F1 averages how well each pattern is found (1 = perfect) over 50 test folds; the lines show one "
           "standard deviation. Guessing with each pattern's share is the fair floor." + note)
st.dataframe(data.f1_table([(label, s) for label, s, _ in rows]), hide_index=True)

left, right = st.columns(2)
with left:
    st.subheader("Right and wrong guesses")
    st.plotly_chart(charts.confusion(run["confusion"]))
    st.caption("One round of 5-fold cross validation: rows are the true pattern, columns the predicted one.")
with right:
    st.subheader("What the model relies on")
    st.plotly_chart(charts.shap_bars(run["shap"]))
    st.caption("Mean absolute SHAP value per group of traits: how far the traits move the prediction for each "
               "pattern. This shows what the model uses, not what causes recovery.")

st.divider()
st.subheader("How each trait splits across the patterns")
overall = tm["overall"]["shares"]
st.markdown("Across all organizations: " + ", ".join(f"{v:.0%} {p}" for p, v in overall.items())
            + ". Traits with the lowest p first.")
cols = st.columns(2)
for i, t in enumerate(tm["traits"]):
    with cols[i % 2].container(border=True):
        st.markdown(f"**{t['trait']}**  \n{t['about']}")
        st.plotly_chart(charts.mix_bar(t["bins"]), key=f"trait_{i}")
        small = [b for b in t["bins"] if b["shares"] is None]
        st.caption(f"p = {t['p']:.3f} (chi-square test, {t['tested_n']} organizations with data)"
                   + ("; not drawn, fewer than 5: " + ", ".join(f"{b['bin']} ({b['n']})" for b in small)
                      if small else ""))
st.caption("These are associations, not causes: region, for example, most likely stands for local reopening rules "
           "and tourism. Several traits were tested, so a p near 0.05 is a lead, not a finding.")
