import streamlit as st
from utils import pipeline as P, ui

st.set_page_config(page_title="DemandLens AI", layout="wide")
up = st.sidebar.file_uploader("Upload sales CSV (same columns as train.csv)", type="csv")
source = up or P.ROOT / "data" / "train.csv"
try:
    m, d, risk, rec, fc = ui.compute(source)
except FileNotFoundError:
    st.error("Put train.csv in data/ (or upload it) and models.joblib in models/.")
    st.stop()
except Exception as e:
    st.error(f"Could not process this data: {e}")
    st.stop()

dates = st.sidebar.date_input("Date range", (d.dt.min(), d.dt.max()), d.dt.min(), d.dt.max())
keep = d.dt.notna()
if len(dates) == 2:
    keep &= d.dt.dt.date.between(*dates)
for col, label in [("store_id", "Store"), ("first_category_id", "Category"), ("product_id", "Product")]:
    pick = st.sidebar.multiselect(label, sorted(d[col].unique()))
    if pick:
        keep &= d[col].isin(pick)
view = d[keep]
if view.empty:
    st.warning("No rows match these filters.")
    st.stop()
pairs = view[P.KEY].drop_duplicates()
st.session_state["data"] = dict(m=m, d=d, view=view, risk=risk.merge(pairs), rec=rec.merge(pairs), fc=fc.merge(pairs))

names = {"overview": "Executive overview", "hidden": "Hidden demand", "forecast": "Forecasting",
         "radar": "Stockout radar", "simulator": "What-if simulator", "recommendations": "Recommendations",
         "model": "Model intelligence"}
st.navigation([st.Page(f"pages/{k}.py", title=v) for k, v in names.items()]).run()
