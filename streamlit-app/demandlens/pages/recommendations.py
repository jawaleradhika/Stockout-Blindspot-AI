import streamlit as st
from utils import ui
st.title("Inventory recommendations")
st.caption("Same priority and action rules as your notebook, over the full data period. Excess stock can't be detected without stock quantities.")
r = ui.state()["rec"]
pick = st.multiselect("Priority", ["High", "Medium", "Low"], ["High", "Medium"])
ui.table(r[r.priority.isin(pick)][["store_id", "product_id", "priority", "action", "reason", "lost_sales"]], "recommendations.csv")
