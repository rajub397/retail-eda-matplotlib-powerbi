-- ============================================================
-- Retail Analytics: MoM Cohort Retention & RFM Segmentation
-- Table: retail_transactions
-- Columns: order_id, customer_id, order_date, region,
--          product_category, quantity, unit_price, discount_pct, revenue
-- ============================================================

-- 1. Monthly Cohort Retention (Count & Retention %)
WITH customer_cohorts AS (
    SELECT
        customer_id,
        MIN(strftime('%Y-%m', order_date)) AS cohort_month
    FROM retail_transactions
    GROUP BY customer_id
),
order_activity AS (
    SELECT DISTINCT
        t.customer_id,
        c.cohort_month,
        strftime('%Y-%m', t.order_date) AS order_month,
        (CAST(strftime('%Y', t.order_date) AS INT) - CAST(SUBSTR(c.cohort_month, 1, 4) AS INT)) * 12
          + (CAST(strftime('%m', t.order_date) AS INT) - CAST(SUBSTR(c.cohort_month, 6, 2) AS INT))
          + 1 AS cohort_index
    FROM retail_transactions t
    JOIN customer_cohorts c
      ON t.customer_id = c.customer_id
),
cohort_counts AS (
    SELECT
        cohort_month,
        cohort_index,
        COUNT(DISTINCT customer_id) AS active_customers
    FROM order_activity
    GROUP BY cohort_month, cohort_index
),
cohort_sizes AS (
    SELECT
        cohort_month,
        active_customers AS cohort_size
    FROM cohort_counts
    WHERE cohort_index = 1
)
SELECT
    cc.cohort_month,
    cc.cohort_index,
    cc.active_customers,
    cs.cohort_size,
    ROUND(100.0 * cc.active_customers / cs.cohort_size, 2) AS retention_pct
FROM cohort_counts cc
JOIN cohort_sizes cs
  ON cc.cohort_month = cs.cohort_month
ORDER BY cc.cohort_month, cc.cohort_index;


-- 2. RFM Segmentation (Recency, Frequency, Monetary + Quintile Scores)
WITH ref_date AS (
    SELECT MAX(date(order_date)) AS max_date
    FROM retail_transactions
),
rfm_base AS (
    SELECT
        t.customer_id,
        CAST(julianday(r.max_date) - julianday(MAX(date(t.order_date))) AS INT) AS recency_days,
        COUNT(DISTINCT t.order_id) AS frequency,
        ROUND(SUM(t.revenue), 2) AS monetary
    FROM retail_transactions t
    CROSS JOIN ref_date r
    GROUP BY t.customer_id, r.max_date
),
rfm_scores AS (
    SELECT
        customer_id,
        recency_days,
        frequency,
        monetary,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm_base
)
SELECT
    customer_id,
    recency_days,
    frequency,
    monetary,
    r_score,
    f_score,
    m_score,
    (r_score || f_score || m_score) AS rfm_cell,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'New / Promising'
        WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
        WHEN r_score <= 2 AND f_score <= 2 THEN 'Hibernating / Lost'
        ELSE 'Needs Attention'
    END AS customer_segment
FROM rfm_scores
ORDER BY monetary DESC;


-- 3. Monthly Revenue & MoM Growth % (Window Function LAG)
WITH monthly_sales AS (
    SELECT
        strftime('%Y-%m', order_date) AS order_month,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT customer_id) AS unique_customers,
        ROUND(SUM(revenue), 2) AS total_revenue
    FROM retail_transactions
    GROUP BY strftime('%Y-%m', order_date)
)
SELECT
    order_month,
    total_orders,
    unique_customers,
    total_revenue,
    LAG(total_revenue) OVER (ORDER BY order_month) AS prev_month_revenue,
    ROUND(
        100.0 * (total_revenue - LAG(total_revenue) OVER (ORDER BY order_month))
        / NULLIF(LAG(total_revenue) OVER (ORDER BY order_month), 0),
        2
    ) AS mom_growth_pct
FROM monthly_sales
ORDER BY order_month;
