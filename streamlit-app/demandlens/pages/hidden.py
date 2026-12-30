import plotly.express as px, streamlit as st
from utils import ui
v = ui.state()["view"]
st.title("Hidden demand")
ui.kpis({"Recorded sales (observed)": f"{v.real_sales.sum():,.0f}", "Demand (estimated)": f"{v.demand_est.sum():,.0f}",
         "Share hidden": f"{v.lost_sales.sum() / max(v.demand_est.sum(), 1e-9):.1%}"})
day = v.groupby("dt")[["real_sales", "demand_est", "lost_sales"]].sum().reset_index()
ui.lines(day, ["real_sales", "demand_est"], "Observed sales and model-estimated demand")
ui.chart(px.bar(day, x="dt", y="lost_sales", title="Estimated demand gap", color_discrete_sequence=ui.COLORS))
p = v.groupby("product_id")[["real_sales", "demand_est", "lost_sales"]].sum().nlargest(50, "lost_sales").reset_index()
st.subheader("Products with the most hidden demand")
ui.table(p, "hidden_demand.csv")
