# AI-Driven Early Warning System for Corporate Bankruptcy Prediction

An integrated analytics application that uses machine learning and financial data analysis to identify potential corporate bankruptcy risk and explore insolvency trends.

## Project Overview

Corporate bankruptcy is often preceded by changes in financial indicators such as liquidity, profitability, and leverage. Identifying these warning signals early can support better financial analysis and risk assessment.

This project develops an AI-driven early warning system using historical Polish corporate financial data to predict bankruptcy risk. It also incorporates Indian insolvency data from the Insolvency and Bankruptcy Board of India (IBBI) to analyse liquidation and resolution trends.

The application combines machine learning, SQL-based data management, financial analytics, and interactive visualisations in a single Streamlit dashboard.

## Key Features

### 1. Overview
- Introduction to the project and its objectives.
- Overview of the analytical modules.

### 2. Bankruptcy Prediction
- Predicts potential bankruptcy risk using an XGBoost classification model.
- Supports sample data and user-uploaded financial data.
- Applies the saved preprocessing pipeline for consistent predictions.
- Provides prediction results and model explanation features.

### 3. Indian Insolvency Analytics
- Analyses IBBI liquidation and resolution datasets.
- Explores insolvency case information and financial trends.
- Provides interactive charts, summary statistics, and data-driven insights.
- Supports analysis of uploaded insolvency datasets.

## Datasets

### Polish Corporate Bankruptcy Dataset
- Source: UCI Machine Learning Repository. (https://archive.ics.uci.edu/dataset/365/polish+companies+bankruptcy+data)
- Contains historical financial indicators of Polish companies.
- Includes five datasets covering different prediction periods (1-year to 5-year).
- Used for data preprocessing, model development, and bankruptcy prediction.

### IBBI Insolvency Dataset
- Source: Insolvency and Bankruptcy Board of India. (https://ibbi.gov.in/claims/cd-summary)
- Includes liquidation and resolution case data.
- Used for descriptive analysis and understanding Indian corporate insolvency trends.

**Note:** Machine learning prediction is performed using the Polish financial dataset. IBBI data is used for descriptive and SQL-based analytics.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend / Dashboard | Streamlit |
| Data Analysis | Pandas, NumPy |
| Machine Learning | Scikit-learn, XGBoost |
| Model Explainability | SHAP |
| Visualisation | Plotly |
| Database | MySQL |
| Database Connectivity | SQLAlchemy, PyMySQL |
| Data Processing | SciPy, Liac-arff |
| Version Control | Git, GitHub |

## Machine Learning Model

The project uses an XGBoost classification model trained on the cleaned 3-year Polish bankruptcy dataset.

The final model uses a tuned classification threshold of **0.11** to improve the identification of potentially bankrupt companies.

### Final Model Evaluation

| Metric | Result |
|---|---:|
| Accuracy | 84.69% |
| Precision | 22.77% |
| Recall | 92.93% |
| F1-Score | 36.58% |
| ROC-AUC | 96.75% |
| PR-AUC | 69.88% |

The model prioritises recall to identify a high proportion of actual bankruptcy cases. The lower precision indicates that some financially healthy companies may also be flagged for further review.

**Important:** Predictions are early-warning indicators, not definitive bankruptcy decisions.

## Database and SQL Analytics

The project uses MySQL to organise and analyse structured financial and insolvency datasets.

Database: `corporate_distress_db`

Key database tables include:
- `polish_financials`
- `ibbi_liquidation`
- `ibbi_resolution`

SQL scripts cover database creation, table creation, data verification, and analytical queries using filtering, grouping, joins, and subqueries.

## Project Structure

```text
Corporate-Bankruptcy-Prediction/
│
├── app/
│   ├── main.py
│   ├── intro.py
│   ├── overview.py
│   ├── prediction.py
│   ├── ibbi_dashboard.py
│   ├── database.py
│   ├── styles.py
│   └── ui.py
│
├── data/
│   ├── polish/
│   │   ├── raw/
│   │   ├── processed/
│   │   └── samples/
│   └── ibbi/
│       ├── raw/
│       └── processed/
│
├── models/
│
├── reports/
│
├── sql/
│
├── src/
│
├── upload_data/
│
├── .streamlit/
│   └── config.toml
│
├── .gitignore
└── requirements.txt
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/VaniSri-04/Corporate-Bankruptcy-Prediction.git
cd Corporate-Bankruptcy-Prediction
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

- Install and start MySQL Server.
- Create the database and tables using the SQL scripts in the `sql/` directory.
- Configure the MySQL password in `.streamlit/secrets.toml`.

Create the file with the following structure:

```toml
[mysql]
password = "YOUR_MYSQL_PASSWORD"
```

Keep your actual credentials private. Never commit `secrets.toml` to GitHub.

### 5. Run the application

```bash
python -m streamlit run app/main.py
```

The Streamlit application will open in your browser.

## Future Scope

- Integration of additional financial datasets.
- Expansion of bankruptcy prediction across different prediction periods.
- Development of more advanced risk-monitoring capabilities.
- Integration of agentic AI and retrieval-augmented generation (RAG) for financial document analysis.
- Deployment with secure cloud database connectivity.

## Project Objective

The objective is to bring together predictive analytics and insolvency data analysis to support early identification of corporate financial risk and a better understanding of bankruptcy and insolvency patterns.

---

**See the signals. Understand the risk.**
