import pandas as pd, streamlit as st
from utils import pipeline as P, ui
s = ui.state(); d, m = s["d"], s["m"]
st.title("Forecasting")
st.caption("Your model forecasts recorded sales (not hidden demand), one day ahead.")
prod = st.selectbox("Product", sorted(s["view"].product_id.unique()))
store = st.selectbox("Store", sorted(s["view"].query("product_id == @prod").store_id.unique()))
h = d[(d.product_id == prod) & (d.store_id == store)].copy()
start = P.summary().get("data", {}).get("test_start")
if start:
    h["predicted (unseen days)"] = pd.Series(P.predict_sales(h, m), index=h.index).where(h.dt >= start)
    ui.lines(h, ["sale_amount", "demand_est", "predicted (unseen days)"], "History and test-period predictions")
else:
    st.info("Add outputs/summary.json to show test-period predictions.")
    ui.lines(h, ["sale_amount", "demand_est"], "History")
last = h.iloc[-1]
st.subheader("Predict the next day")
plan = {"discount": st.number_input("Planned discount value", value=float(last.discount)),
        "holiday_flag": int(st.checkbox("Holiday", bool(last.holiday_flag))),
        "activity_flag": int(st.checkbox("Promotion", bool(last.activity_flag)))}
out = P.next_day(h.drop(columns="predicted (unseen days)", errors="ignore"), m, plan)
ui.kpis({f"Forecast for {out.dt.iloc[0]:%d %b %Y}": f"{out.forecast.iloc[0]:.2f}"})
st.caption("Weather is carried forward from the last day.")
ui.table(out[P.KEY + ["dt", "forecast"]], "forecast.csv")
