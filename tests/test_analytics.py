import sqlite3
import pandas as pd
import pytest


def get_sample_orders():
    return pd.DataFrame(
        {
            "order_id": [1, 2, 3, 4],
            "customer_id": ["C1", "C1", "C2", "C3"],
            "order_date": pd.to_datetime(
                ["2025-01-10", "2025-02-15", "2025-01-20", "2025-03-05"]
            ),
            "amount": [120.0, 80.0, 200.0, 50.0],
        }
    )


def test_order_amounts_positive():
    df = get_sample_orders()
    assert (df["amount"] > 0).all()
    assert df["order_id"].is_unique


def test_rfm_aggregation():
    df = get_sample_orders()
    snapshot_date = pd.Timestamp("2025-03-31")
    rfm = df.groupby("customer_id").agg(
        recency=("order_date", lambda x: (snapshot_date - x.max()).days),
        frequency=("order_id", "count"),
        monetary=("amount", "sum"),
    )
    assert rfm.loc["C1", "frequency"] == 2
    assert rfm.loc["C1", "monetary"] == pytest.approx(200.0)
    assert rfm.loc["C3", "recency"] == 26


def test_cohort_retention_query():
    df = get_sample_orders()
    df["order_month"] = df["order_date"].dt.strftime("%Y-%m")
    conn = sqlite3.connect(":memory:")
    df.to_sql("orders", conn, index=False)

    query = """
    WITH cohorts AS (
        SELECT customer_id, MIN(order_month) AS cohort_month
        FROM orders
        GROUP BY customer_id
    )
    SELECT c.cohort_month, o.order_month, COUNT(DISTINCT o.customer_id) AS active_users
    FROM orders o
    JOIN cohorts c ON o.customer_id = c.customer_id
    GROUP BY c.cohort_month, o.order_month
    ORDER BY c.cohort_month, o.order_month;
    """
    result = pd.read_sql_query(query, conn)
    conn.close()

    assert not result.empty
    jan_cohort = result[result["cohort_month"] == "2025-01"]
    assert jan_cohort.iloc[0]["active_users"] == 2
    assert jan_cohort.iloc[1]["active_users"] == 1
