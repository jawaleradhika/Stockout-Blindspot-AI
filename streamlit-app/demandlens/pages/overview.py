import plotly.express as px, streamlit as st
from utils import ui
s = ui.state(); v, r = s["view"], s["risk"]
st.title("Executive overview")
ui.kpis({"Products": f"{v.product_id.nunique():,}", "Hidden demand (estimated)": f"{v.lost_sales.sum():,.0f}",
         "Store-products at high risk": f"{(r.band == 'High').sum():,}",
         "Next-day sales forecast": f"{s['fc'].forecast.sum():,.0f}"})
st.caption("Date filter applies to history. Risk and forecast are for the day after the last date in the data. "
           "Lost revenue isn't shown because the data has no prices.")
ui.lines(v.groupby("dt")[["real_sales", "demand_est"]].sum().reset_index(), ["real_sales", "demand_est"], "Recorded sales and estimated demand")
ui.chart(px.pie(r, names="band", hole=.65, color="band", color_discrete_map=ui.RAG, title="Shortage risk tomorrow"))
