import streamlit as st
from utils import ui
s = ui.state()
st.title("Stockout radar")
st.caption("Risk = model probability of being out of stock 6+ hours tomorrow. Red is 70%+, amber 40–70%, green under 40%. "
           "The data has no stock quantities.")
t = s["risk"].merge(s["fc"][["store_id", "product_id", "forecast"]]).sort_values("risk", ascending=False)
band = st.multiselect("Risk category", list(ui.RAG), ["High", "Medium"])
t = t[t.band.isin(band)][["store_id", "product_id", "risk", "band", "forecast", "oos_hrs"]]
st.dataframe(t.head(500).style.map(lambda b: f"color:{ui.RAG[b]}", subset=["band"]), hide_index=True)
st.download_button("Download CSV", t.to_csv(index=False), "stockout_risk.csv")
