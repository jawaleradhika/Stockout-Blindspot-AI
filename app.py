import json
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Stockout Blindspot AI", page_icon="📦", layout="wide")
OUT = Path("outputs")


@st.cache_data
def load():
    rec = pd.read_csv(OUT / "recommendations.csv")
    summary = json.loads((OUT / "summary.json").read_text())
    return rec, summary


try:
    rec, summary = load()
except FileNotFoundError:
    st.error("Results not found. Run the notebook first so that outputs/recommendations.csv exists.")
    st.stop()

st.title("📦 Stockout Blindspot AI")
st.caption("Estimates the demand that was lost while products were out of stock, "
           "predicts tomorrow's shortages and says where to add stock first.")

# ---------- headline numbers ----------
h = summary["hidden_demand"]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Recorded sales", f"{h['real_sales']:,.0f}")
c2.metric("Estimated true demand", f"{h['demand_est']:,.0f}")
c3.metric("Hidden demand", f"{h['hidden_pct']:.1f}%",
          help=f"Rough range {h['hidden_pct_low']:.1f}% to {h['hidden_pct_high']:.1f}%")
c4.metric("High-priority store-products", f"{int((rec['priority'] == 'High').sum()):,}")

# ---------- sidebar filters ----------
st.sidebar.header("Filters")
prio = st.sidebar.multiselect("Priority", ["High", "Medium", "Low"], default=["High", "Medium"])
stores = st.sidebar.multiselect("Store", sorted(rec["store_id"].unique()))
products = st.sidebar.multiselect("Product", sorted(rec["product_id"].unique()))
top_n = st.sidebar.slider("Rows to show", 10, 200, 50, step=10)

view = rec[rec["priority"].isin(prio)]
if stores:
    view = view[view["store_id"].isin(stores)]
if products:
    view = view[view["product_id"].isin(products)]

tab1, tab2, tab3, tab4 = st.tabs(["Where to add stock", "Shortage risk tomorrow",
                                  "Look up one product", "How it works"])

with tab1:
    st.subheader("Biggest lost-sales opportunities")
    cols = ["store_id", "product_id", "priority", "action", "real_sales", "demand_est",
            "lost_sales", "lost_pct", "suggested_stock_increase_pct", "shortage_risk_tomorrow"]
    show = view.sort_values("lost_sales", ascending=False).head(top_n)[cols]
    st.dataframe(show, hide_index=True)
    st.download_button("Download this table (CSV)", show.to_csv(index=False), "stock_recommendations.csv")
    st.subheader("Lost sales by product (top 15)")
    chart = view.groupby("product_id")["lost_sales"].sum().nlargest(15)
    chart.index = chart.index.astype(str)
    st.bar_chart(chart)

with tab2:
    st.subheader("Products most likely to be out of stock 6+ hours tomorrow")
    risk = view.sort_values("shortage_risk_tomorrow", ascending=False).head(top_n)
    st.dataframe(risk[["store_id", "product_id", "shortage_risk_tomorrow", "risk_band", "priority", "action"]],
                 hide_index=True)

with tab3:
    st.subheader("Check one store-product")
    s = st.selectbox("Store", sorted(rec["store_id"].unique()))
    p = st.selectbox("Product", sorted(rec.loc[rec["store_id"] == s, "product_id"].unique()))
    row = rec[(rec["store_id"] == s) & (rec["product_id"] == p)].iloc[0]
    a, b, c = st.columns(3)
    a.metric("Recorded sales", f"{row['real_sales']:,.1f}")
    b.metric("Estimated demand", f"{row['demand_est']:,.1f}",
             delta=f"+{row['lost_sales']:,.1f} hidden")
    c.metric("Shortage risk tomorrow", f"{row['shortage_risk_tomorrow'] * 100:.0f}%")
    st.write(f"**Suggested action:** {row['action']}")
    st.write(f"Likely range of lost sales: {row['lost_low']:,.1f} to {row['lost_high']:,.1f} "
             f"(over {int(row['days'])} days, {int(row['stockout_days'])} of them with a stockout).")

with tab4:
    st.markdown(
        "1. **Hidden demand model** hides hours of sales on days with no stockout, learns to get them back, "
        "then is applied to real stockout days.\n"
        "2. **Shortage model** predicts if a product will be out of stock 6+ hours tomorrow.\n"
        "3. **Priority** ranks store-products by estimated lost sales (top 10% = High, next 20% = Medium).\n\n"
        "**Limits:** hidden demand is an estimate, not a measured value. The ranges are rough bands."
    )
    st.json(summary)
