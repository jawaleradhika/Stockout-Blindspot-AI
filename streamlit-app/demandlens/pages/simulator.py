import pandas as pd, plotly.express as px, streamlit as st
from utils import ui
st.title("What-if simulator")
st.info("This is simple arithmetic on numbers you enter, not a model prediction. Demand is assumed to be the same every day.")
base = float(ui.state()["fc"].forecast.mean())
res = []
for col, name in zip(st.columns(2), ["Scenario A", "Scenario B"]):
    with col:
        st.subheader(name)
        stock = st.number_input("Stock on hand", 0.0, value=5.0, key=name + "s")
        dem = st.number_input("Daily demand", 0.0, value=round(base, 2), key=name + "d")
        lead = st.slider("Supplier lead time (days)", 0, 14, 3, key=name + "l")
        qty = st.number_input("Replenishment quantity", 0.0, value=5.0, key=name + "q")
    level = stock
    for day in range(1, 15):
        if day == lead + 1:
            level += qty
        sold = min(level, dem); level -= sold
        res.append(dict(scenario=name, day=day, stock=level, unmet=dem - sold))
r = pd.DataFrame(res)
ui.kpis({f"{n}: unmet demand, 14 days": f"{g.unmet.sum():.1f}" for n, g in r.groupby("scenario")})
for y, title in [("stock", "Closing stock"), ("unmet", "Unmet demand per day")]:
    ui.chart(px.line(r, x="day", y=y, color="scenario", title=title, color_discrete_sequence=ui.COLORS))
