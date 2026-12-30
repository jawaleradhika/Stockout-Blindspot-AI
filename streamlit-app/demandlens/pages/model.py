import numpy as np, pandas as pd, plotly.express as px, streamlit as st
from utils import pipeline as P, ui
s = ui.state(); m = s["m"]
st.title("Model intelligence")
st.markdown("LightGBM forecast, hidden-demand (plus 10th/90th percentile) and shortage models, with Ridge and simple-rule baselines. "
            "Split by time: about 70% train, 15% validation, 15% test.")
st.subheader("Test results saved in your notebook")
st.dataframe(pd.read_csv(P.ROOT / "outputs" / "notebook_test_metrics.csv"), hide_index=True)
st.json(P.summary())
p = P.ROOT / "outputs" / "test_predictions.csv"
if p.exists():
    t = pd.read_csv(p).sample(frac=1, random_state=42).head(5000)
    ui.chart(px.scatter(t, x="actual", y="predicted", opacity=.3, title="Actual and predicted, test sample"))
g = m["forecast_model"].booster_.feature_importance("gain")
imp = pd.DataFrame({"feature": m["forecast_features"], "gain %": 100 * g / g.sum()}).sort_values("gain %")
ui.chart(px.bar(imp, x="gain %", y="feature", orientation="h", title="Forecast feature importance"))
