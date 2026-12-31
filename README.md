# 📦 Stockout Blindspot AI
### Predicting Demand That Businesses Cannot See

**An AI-powered retail intelligence system for hidden demand estimation, demand forecasting, stockout risk prediction, and inventory optimization.**

> Because an empty shelf doesn't mean empty demand.

## 🔗 Project Links

- **Live Website:** [Stockout Blindspot AI](https://frabjous-crepe-ed801e.netlify.app/)
- **GitHub Repository:** [Stockout Blindspot AI](https://github.com/jawaleradhika/Stockout-Blindspot-AI)
- **Dataset:** [FreshRetailNet-50K](https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-LT)

## 🚀 Project Overview

In retail, when a product goes out of stock, its recorded sales may drop to zero. However, this does not necessarily mean customer demand has disappeared. Customers may still want the product, but the business cannot record sales for items that are unavailable.

This creates a major challenge for traditional demand forecasting systems: **sales data can underestimate actual customer demand during stockout periods.**

**Stockout Blindspot AI** addresses this problem by combining machine learning, retail analytics, and inventory intelligence to estimate potentially hidden demand and identify future stock shortage risks.

The project uses the **FreshRetailNet-50K dataset** and presents its analytical outputs through an interactive Streamlit application called **DemandLens**.

## 🎯 Project Objectives

- Identify demand that may be hidden by product stockouts.
- Forecast future product demand using historical retail data.
- Predict potential stock shortages.
- Estimate potentially lost sales during product unavailability.
- Generate data-driven inventory recommendations.
- Help businesses make more informed inventory planning decisions.

## ✨ Key Features

| Feature | Description |
|---|---|
| Demand Forecasting | Predicts future demand using historical sales and engineered features. |
| Hidden Demand Estimation | Estimates potential demand lost during stockout periods. |
| Stockout Risk Prediction | Identifies products that may experience significant shortages the following day. |
| Inventory Recommendations | Highlights products that may require additional stock. |
| Priority Classification | Organizes inventory recommendations into High, Medium, and Low priorities. |
| Product-Level Analysis | Provides insights into individual store-product combinations. |
| Interactive Dashboard | Displays demand insights, shortage risks, and inventory recommendations. |
| Data Visualization | Makes complex retail patterns easier to understand through charts and tables. |

## 🧠 Machine Learning Methodology

The project follows a structured machine learning workflow consisting of data preparation, exploratory analysis, feature engineering, model development, evaluation, and inventory insights.

### 1. Data Preparation and Exploratory Data Analysis

- Loaded and examined retail sales and stock availability data.
- Handled missing values and duplicate records.
- Processed date and inventory-related information.
- Analyzed daily sales trends and weekday patterns.
- Investigated stockout frequency and duration.
- Explored relationships between sales, discounts, weather, and other contextual variables.
- Identified how stock unavailability affects recorded sales.

### 2. Feature Engineering

Created features to capture historical demand patterns and retail behavior, including:

- Lag features: Previous-day and previous-week sales.
- Rolling averages: 7-day and 14-day historical patterns.
- Calendar features: Day of week and date-related information.
- Stockout history: Previous stockout indicators and rolling stockout patterns.
- Additional product, store, discount, and contextual features.

Same-day stockout information is excluded from the demand forecasting features to reduce data leakage.

### 3. Demand Forecasting

Developed forecasting models to predict product demand using historical sales and relevant features.

**Models and approaches:**
- Ridge Regression
- LightGBM Regression
- Historical average baseline
- Previous-week demand baseline
- Rolling-average baseline

**Model development:**
- Chronological data splitting.
- Time-series cross-validation.
- Hyperparameter tuning.
- Feature importance analysis.
- Forecast error analysis.
- Comparison with baseline models.

**Evaluation metrics:**
- WAPE — Weighted Absolute Percentage Error
- MAE — Mean Absolute Error
- RMSE — Root Mean Squared Error
- R² — Coefficient of Determination

### 4. Hidden Demand Estimation

This is one of the central components of Stockout Blindspot AI.

Recorded sales can be lower than actual demand when products are unavailable. The project uses a simulation-based approach to investigate this hidden demand.

**Approach:**

1. Learns hourly product sales patterns from periods with product availability.
2. Identifies clean days without observed stockouts.
3. Applies real stockout patterns to selected clean days.
4. Masks sales during simulated unavailable hours.
5. Trains machine learning models to estimate full-day demand.
6. Compares estimated demand against observed sales and baseline estimates.
7. Applies the trained approach to actual stockout periods.

The project also generates approximate lower and upper demand estimates.

**Important limitation:** These are model-based estimates rather than directly observed lost demand. Simulated stockout patterns cannot fully reproduce real-world customer behavior during actual shortages.

### 5. Shortage Risk Prediction

A classification model identifies store-product combinations that may experience significant stockouts on the following day.

**Prediction target:** Whether the next day will have at least 6 stockout hours.

**Approach:**
- LightGBM classification.
- Historical demand and inventory-related features.
- Time-based training, validation, and testing.
- Comparison with simple historical stockout baselines.

**Evaluation metrics:**
- ROC-AUC
- PR-AUC
- Recall in the top 10%

### 6. Inventory Recommendations

The project combines estimated hidden demand, historical sales, and shortage predictions to generate inventory insights.

Recommendations include:

- Recorded sales.
- Estimated demand.
- Potentially lost sales.
- Estimated hidden demand percentage.
- Suggested additional stock.
- Predicted shortage risk.
- Inventory priority classification.
- Suggested actions for inventory planning.

Recommendations are categorized into **High, Medium, and Low** priorities to help identify store-product combinations that deserve attention.

---

## 📊 Interactive Application — DemandLens

**DemandLens** is the Streamlit application developed as the interactive interface for Stockout Blindspot AI.

It converts the project's machine learning outputs into accessible visual insights, allowing users to explore demand patterns, identify inventory risks, and review recommendations.

### Dashboard Sections

| Section | Functionality |
|---|---|
| Overview | Displays recorded sales, estimated demand, hidden demand, and high-priority products. |
| Where to Add Stock | Shows inventory recommendations with priority-based filtering. |
| Shortage Risk Tomorrow | Displays predicted next-day stockout risks. |
| Product Lookup | Allows users to explore individual product-level insights. |
| How It Works | Explains the methodology and interpretation of project outputs. |

### Interactive Capabilities

- Store and product filters.
- Priority-based filtering.
- Top-N recommendation selection.
- Interactive visualizations.
- Product-level demand and risk analysis.
- CSV export of inventory recommendations.
- Suggested inventory actions.

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Manipulation | Pandas, NumPy |
| Machine Learning | LightGBM, Scikit-learn |
| Statistical Analysis | SciPy, Statsmodels |
| Data Visualization | Matplotlib, Seaborn |
| Model Explainability | SHAP |
| Model Serialization | Joblib |
| Interactive Dashboard | Streamlit |
| Website Development | HTML, CSS, JavaScript |
| Development Environment | Jupyter Notebook |
| Version Control | Git, GitHub |

## 📁 Project Structure

```text
Stockout-Blindspot-AI/
│
├── antigravity-website/
│   ├── index.html
│   └── manifest.json
│
├── deployment/
│
├── notebooks/
│   ├── README.md
│   └── Stockout Blindspot AI.ipynb
│
├── streamlit-app/
│   │
│   ├── demandlens/
│   │   ├── .streamlit/
│   │   ├── data/
│   │   ├── models/
│   │   ├── outputs/
│   │   ├── pages/
│   │   ├── utils/
│   │   ├── README.md
│   │   ├── app.py
│   │   └── requirements.txt
│   │
│   └── README.md
│
├── .gitattributes
├── README.md
└── Stockout_Blindspot_AI_Radhika_Jawale.pptx
```

### Repository Components

- **antigravity-website/** — Website interface for introducing the project.
- **deployment/** — Deployment-related resources.
- **notebooks/** — Jupyter Notebook containing data analysis, feature engineering, model development, and evaluation.
- **streamlit-app/** — Streamlit application documentation and application files.
- **streamlit-app/demandlens/** — Main DemandLens application, including data, models, outputs, pages, and utility modules.
- **Stockout_Blindspot_AI_Radhika_Jawale.pptx** — Project presentation.

## 📂 Dataset

**Dataset:** FreshRetailNet-50K

**Source:** [FreshRetailNet-50K — Hugging Face](https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-LT)

The dataset contains retail information used to investigate sales behavior, product availability, and stockout-related demand patterns.

**Data splitting approach:**

The notebook uses a chronological split of the loaded training data:

| Dataset Split | Proportion |
|---|---:|
| Training | 70% |
| Validation | 15% |
| Testing | 15% |

Chronological splitting helps preserve the temporal order of retail observations and provides a more realistic evaluation setup for forecasting.

## 📈 Model Outputs

The notebook generates model artifacts and analytical outputs that support the Streamlit dashboard.

| Output File | Purpose |
|---|---|
| `test_predictions.csv` | Contains test-period demand forecasting predictions. |
| `recommendations.csv` | Contains store-product inventory recommendations. |
| `shortage_tomorrow.csv` | Contains predicted next-day shortage risks. |
| `summary.json` | Stores summary results and evaluation information. |
| `models.joblib` | Stores trained machine learning models and associated metadata. |

## ⚙️ Running the Application

### Prerequisites

- Python installed.
- Git installed.
- Required project output files available.

### Step 1: Clone the Repository

```bash
git clone https://github.com/jawaleradhika/Stockout-Blindspot-AI.git
```

### Step 2: Open the Project Directory

```bash
cd Stockout-Blindspot-AI
```

### Step 3: Navigate to the Streamlit Application

```bash
cd streamlit-app/demandlens
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Launch DemandLens

```bash
streamlit run app.py
```

The application will launch locally in your browser.

**Note:** The required project outputs must be generated and available in the expected application directories before running the dashboard.

---

## ⚠️ Limitations and Considerations

- Actual uncensored demand is not available for every stockout period.
- Hidden demand is estimated through a simulation-based methodology.
- Real-world stockout behavior may differ from simulated stockout patterns.
- Estimated demand intervals are approximate and are not guaranteed statistical confidence intervals.
- Inventory recommendations are decision-support suggestions and should be evaluated alongside actual business conditions.

## 🔮 Future Scope

Potential future enhancements include:

- Integration with live inventory management systems.
- Real-time stock availability monitoring.
- More advanced demand estimation methods.
- Improved model calibration using verified uncensored demand data.
- Automated inventory alerts.
- Store-level and product-category forecasting.
- More detailed inventory optimization and replenishment planning.

## 🔗 Project Links

- **GitHub Repository:** [Stockout Blindspot AI](https://github.com/jawaleradhika/Stockout-Blindspot-AI)
- **Dataset:** [FreshRetailNet-50K](https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-LT)

## 👩‍💻 Author

**Radhika Jawale**

Data Science & Analytics

---

⭐ If you find this project interesting, consider starring the repository!

**Stockout Blindspot AI**

*Turning invisible demand into actionable inventory insights.*
