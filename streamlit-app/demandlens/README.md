# DemandLens AI
1. Run your notebook once (it creates `outputs/`).
2. Copy `outputs/models.joblib` into `models/`; copy `summary.json` and `test_predictions.csv` into `outputs/`; copy `train.csv` into `data/`.
3. `pip install -r requirements.txt`
4. `streamlit run app.py`

Use the same Python library versions that trained the models. Only load a `models.joblib` you made yourself.

Limits: no prices (no revenue), no stock quantities, next-day forecast only, hidden demand validated on simulated stockouts only.
