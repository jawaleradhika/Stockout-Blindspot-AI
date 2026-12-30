import pandas as pd, plotly.express as px, streamlit as st
from utils import pipeline as P

COLORS = ["#8b7cf6", "#22d3ee", "#60a5fa"]
RAG = {"High": "#f87171", "Medium": "#fbbf24", "Low": "#34d399"}

@st.cache_resource(show_spinner="Running your models. The first run takes a few minutes.")
def compute(source):
    m = P.load_models()
    d = P.run(pd.read_csv(source), m)
    risk = P.shortage_risk(d, m)
    return m, d, risk, P.recommend(d, risk), P.next_day(d, m)

def state():
    return st.session_state["data"]

def chart(fig):
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=0, r=0, t=40, b=0), legend_title_text="")
    st.plotly_chart(fig)

def lines(df, cols, title):
    chart(px.line(df, x="dt", y=cols, title=title, color_discrete_sequence=COLORS))

def kpis(items):
    for col, (k, v) in zip(st.columns(len(items)), items.items()):
        col.metric(k, v, border=True)

def table(df, name):
    st.dataframe(df, hide_index=True)
    st.download_button("Download CSV", df.to_csv(index=False), name)
