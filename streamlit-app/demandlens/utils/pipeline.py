"""Feature logic copied from the notebook (sections 3, 6, 13, 14, 15). No Streamlit here."""
import json
from pathlib import Path
import joblib, numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KEY = ["store_id", "product_id"]
IDS = KEY + ["first_category_id", "second_category_id", "third_category_id", "management_group_id"]
EXTRA = ["discount", "holiday_flag", "activity_flag", "precpt", "avg_temperature", "avg_humidity", "avg_wind_level"]
REQUIRED = IDS + EXTRA + ["dt", "sale_amount", "hours_sale", "hours_stock_status"]

def arr(col):
    return np.stack(col.map(lambda s: np.array(s.strip("[]").split(), dtype=float)).values)

def history(d):
    g = d.groupby(KEY)
    d["lag1"], d["lag7"] = g.sale_amount.shift(1), g.sale_amount.shift(7)
    d["roll7"] = g.sale_amount.transform(lambda s: s.shift(1).rolling(7).mean())
    d["roll14"] = g.sale_amount.transform(lambda s: s.shift(1).rolling(14, min_periods=7).mean())
    d["oos_yday"] = g.oos_hrs.shift(1)
    d["oos_roll7"] = g.oos_hrs.transform(lambda s: s.shift(1).rolling(7, min_periods=1).mean())
    return d

def run(raw, m):
    miss = [c for c in REQUIRED if c not in raw.columns]
    if miss:
        raise ValueError("CSV is missing columns: " + ", ".join(miss))
    d = raw.copy()
    d["dt"] = pd.to_datetime(d.dt, dayfirst=True)
    num = d.select_dtypes("number").columns
    d[num] = d[num].fillna(d[num].median())
    d = d.drop_duplicates(KEY + ["dt"]).sort_values(KEY + ["dt"]).reset_index(drop=True)
    sales, oos = arr(d.hours_sale), arr(d.hours_stock_status)
    d = d.drop(columns=["hours_sale", "hours_stock_status"])
    d["oos_hrs"], d["dow"] = oos.sum(1), d.dt.dt.dayofweek
    d = history(d)

    # hidden demand on real stockout days
    obs, so = sales.sum(1), d.oos_hrs.values > 0
    d["real_sales"], d["demand_est"], d["lost_low"], d["lost_high"] = obs, obs, 0.0, 0.0
    if so.any():
        s, mask = d[so], oos[so]
        share = m["hidden_profile"].reindex(s.product_id.values).fillna(1 / 24).values
        share_in = (share * (1 - mask)).sum(1)
        X = s.reset_index(drop=True).assign(obs=obs[so], mask_hrs=mask.sum(1), share_in=share_in,
                                            base=obs[so] / np.maximum(share_in, .05))
        X = pd.concat([X, pd.DataFrame(mask, columns=[f"m{h}" for h in range(24)])], axis=1)[m["hidden_features"]]
        hd, adj = m["hidden_demand_model"], m["range_adjust"]
        d.loc[so, "demand_est"] = np.maximum(hd.predict(X, num_iteration=hd.best_iteration_), obs[so])
        d.loc[so, "lost_low"] = np.maximum(m["hidden_q10"].predict(X) - adj, obs[so]) - obs[so]
        d.loc[so, "lost_high"] = np.maximum(m["hidden_q90"].predict(X) + adj, obs[so]) - obs[so]
    d["lost_sales"] = d.demand_est - d.real_sales
    return d

def predict_sales(d, m):
    return np.clip(m["forecast_model"].predict(d[m["forecast_features"]]), 0, None)

def next_day(d, m, plan=None):
    """One day ahead. Unknown planned inputs are carried forward unless overridden."""
    last = d.dt.max()
    new = d[d.dt == last].copy()
    new["dt"], new["dow"] = last + pd.Timedelta(days=1), (last.dayofweek + 1) % 7
    new[["sale_amount", "oos_hrs"]] = np.nan
    for k, v in (plan or {}).items():
        new[k] = v
    recent = d[d.dt > last - pd.Timedelta(days=21)]
    f = history(pd.concat([recent, new]).sort_values(KEY + ["dt"]))
    f = f[f.dt > last].copy()
    f["forecast"] = predict_sales(f, m)
    return f

def shortage_risk(d, m):
    g = d.groupby(KEY)
    sh = d.assign(oos_roll7_now=g.oos_hrs.transform(lambda s: s.rolling(7, min_periods=1).mean()),
                  sales_roll7_now=g.sale_amount.transform(lambda s: s.rolling(7, min_periods=1).mean()),
                  next_dow=(d.dow + 1) % 7)
    now = sh[sh.dt == sh.dt.max()].copy()
    now["risk"] = m["shortage_model"].predict_proba(now[m["shortage_features"]])[:, 1]
    now["band"] = pd.cut(now.risk, [-.01, .4, .7, 1], labels=["Low", "Medium", "High"]).astype(str)
    return now

def recommend(d, risk):
    r = d.groupby(KEY).agg(days=("dt", "count"), real_sales=("real_sales", "sum"),
                           demand_est=("demand_est", "sum"), lost_sales=("lost_sales", "sum")).reset_index()
    hi, mid = r.lost_sales.quantile(.9), r.lost_sales.quantile(.7)
    pos = r.lost_sales > 0
    r["priority"] = np.select([pos & (r.lost_sales >= hi), pos & (r.lost_sales >= mid)], ["High", "Medium"], "Low")
    r = r.merge(risk[KEY + ["risk", "band"]], on=KEY, how="left").fillna({"risk": 0, "band": "Low"})
    H, M, x = r.priority == "High", r.priority == "Medium", r.risk >= .7
    r["action"] = np.select([H & x, H, M & x, M], ["Add stock now", "Raise regular order size",
                            "Watch closely", "Review order next cycle"], "No action needed")
    r["reason"] = [f"{a:.1f} units of estimated lost sales ({p} priority); {k:.0%} shortage risk tomorrow"
                   for a, p, k in zip(r.lost_sales, r.priority, r.risk)]
    return r.sort_values("lost_sales", ascending=False)

def load_models():
    return joblib.load(ROOT / "models" / "models.joblib")

def summary():
    p = ROOT / "outputs" / "summary.json"
    return json.loads(p.read_text()) if p.exists() else {}
