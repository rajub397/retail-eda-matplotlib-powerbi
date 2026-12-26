# Retail EDA, Cohort Retention & Executive Dashboard

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Analytics-150458?logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-11557C?logo=plotly&logoColor=white)
![Pytest](https://img.shields.io/badge/Tested_with-pytest-0A9EDC?logo=pytest&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/CI-GitHub_Actions-2088FF?logo=githubactions&logoColor=white)

An end-to-end **retail analytics** project combining **SQL cohort retention** (CTEs & SQLite), **RFM customer segmentation**, automated **data quality checks**, a **Power BI–style executive dashboard** built in Python/Matplotlib, and **pytest CI** via GitHub Actions.

---

## Executive Dashboard

![Retail Executive Overview Dashboard](reports/powerbi_overview.png)

---

## Analytics Workflow

```mermaid
flowchart LR
    A[Retail Data<br/>Generation & Loading] --> B[Data Quality Checks<br/>Positive Amounts & Unique IDs]
    B --> C[SQLite Analytics<br/>sql/ CTEs & Cohorts]
    B --> D[RFM Segmentation<br/>Recency · Frequency · Monetary]
    C --> E[Executive Dashboard<br/>reports/powerbi_overview.png]
    D --> E
    E --> F[Automated CI<br/>pytest & GitHub Actions]
```

---

## Key Features

- **SQL Cohort Retention Analysis:** Tracks active and retained customers across monthly cohorts using CTEs in SQLite (`sql/`).
- **RFM Customer Segmentation:** Computes Recency, Frequency, and Monetary metrics per customer against a snapshot date.
- **Data Quality Validation:** Checks for positive order amounts and unique order IDs before downstream reporting.
- **Executive Dashboard Visual:** Generates a Power BI–style KPI overview in Python/Matplotlib (`reports/powerbi_overview.png`).
- **Automated Testing & CI:** Runs unit tests on data quality and RFM logic with `pytest` and GitHub Actions on every push to `main`.

---

## Project Structure

```text
retail-eda-matplotlib-powerbi/
├── .github/workflows/      # GitHub Actions CI workflow (pytest)
├── reports/
│   └── powerbi_overview.png # Generated executive KPI dashboard
├── sql/                    # MoM cohort retention & RFM SQL queries
├── src/                    # Retail data generation, analytics & plotting scripts
├── tests/                  # pytest unit tests (data quality & RFM logic)
├── requirements.txt        # Python dependencies
├── .gitignore
└── README.md
```

---

## Running Locally & Testing

Install dependencies and run the test suite:

```bash
pip install -r requirements.txt
pytest -v
```

---

## Tech Stack

| Layer | Tools |
| :--- | :--- |
| **Language** | Python |
| **Analytics & SQL** | SQLite (CTEs), Pandas |
| **Visualization** | Matplotlib (`powerbi_overview.png`) |
| **Testing & CI** | `pytest`, GitHub Actions |

---

Built by **Begari Raju** — [github.com/rajub397](https://github.com/rajub397)
