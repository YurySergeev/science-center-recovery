"""Forecasting: five models tested on years already known, and the median FY26-28 forecast per pattern."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import streamlit as st                                    # noqa: E402
from app import charts, data                              # noqa: E402

st.set_page_config(page_title="Forecasting", layout="wide")
st.title("Forecasting")
st.markdown("Each model forecasts every organization's index 1-3 years ahead. The models were first tested on years "
            "that are already known (forecasting FY23-25 from FY22-24), then used for FY26-28.")

fc, ov = data.load("forecast"), data.load("overview")
models = list(fc["models"])
c1, c2 = st.columns(2)
model = c1.selectbox("Model", models, index=models.index("reversion_trend"), format_func=fc["models"].get)
strength = None
if model == "reversion_trend":
    strength = c2.select_slider("Bounce-back strength (share of the gap to the recent average closed each year)",
                                options=fc["strengths"], value=0.5)
run = data.forecast_run(model, strength)
if run is None:
    st.info("This combination wasn't computed.")
    st.stop()

st.plotly_chart(charts.forecast_chart(ov["years"], ov["patterns"], run["forecast"]))
st.caption("Solid: each pattern's median index (an index above 2.0 counted as 2.0). Dashed: the median of its "
           "members' forecasts, with the median range shaded.")
st.subheader("Errors on years already known")
st.dataframe(data.backtest_table(run), hide_index=True)
st.caption("MASE = the model's average error divided by the error of 'no change' (next year = this year); under 1 "
           "beats no change. n = forecasts scored. Three years ahead can only be tested from FY22, where the recent "
           "average is just the FY22 value, so the bounce-back strength makes no difference there.")

with st.expander("The models"):
    st.markdown("""
- **No change:** next year = this year.
- **AR(1):** A(t) = c + phi x A(t-1), one line fitted across all organizations.
- **Smoothing, own curve:** damped-trend exponential smoothing on each organization's curve.
- **Smoothing, pattern median:** the same on the pattern's median curve, shifted onto each organization.
- **Bounce-back + trend:** each organization moves part of the way back to its own recent average, plus its
  pattern's latest typical yearly change, counted half as much each year further ahead:
  forecast(h) = last + (1 - (1 - s)^h) x (m - last) + g x (0.5 + ... + 0.5^h),
  with s the bounce-back strength, m the organization's recent average and g the pattern's change.
""")
