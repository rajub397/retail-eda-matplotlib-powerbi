# Retail EDA, Cohort Retention & Executive Dashboard

End-to-end retail analytics project featuring SQL cohort retention analysis, RFM customer segmentation, a Power BI–style executive dashboard built in Python/Matplotlib, and automated Pytest CI checks.

## Key Features
- **SQL Cohort Retention Analysis:** Tracks active and retained customers across monthly cohorts using CTEs and SQLite.
- **RFM Segmentation:** Computes Recency, Frequency, and Monetary metrics per customer against a snapshot date.
- **Data Quality Checks:** Validates positive order amounts and unique order IDs.
- **Executive Dashboard Visual:** Power BI–style KPI overview generated with Python and Matplotlib (`reports/powerbi_overview.png`).
- **Automated Testing & CI:** Unit tests verified with `pytest` and GitHub Actions CI on every push to `main`.

## Project Structure

    retail-eda-matplotlib-powerbi/
    ├── .github/workflows/ci.yml   # GitHub Actions CI pipeline
    ├── reports/                   # Dashboard visuals
    ├── tests/test_analytics.py    # Pytest unit tests (data quality, RFM, cohorts)
    └── README.md

## Running Tests Locally

    pip install pytest pandas
    pytest -v

*Built by Begari Raju (https://github.com/rajub397).*
