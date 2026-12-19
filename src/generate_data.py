"""Generate a synthetic retail transactions dataset for EDA and Power BI."""

from pathlib import Path
import numpy as np
import pandas as pd


def generate_retail_data(
    output_path: str = "data/retail_transactions.csv",
    n_rows: int = 25000,
    seed: int = 42,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    n_customers = 3000
    customer_ids = [f"CUST-{i:05d}" for i in range(1, n_customers + 1)]
    categories = ["Electronics", "Apparel", "Home & Kitchen", "Books", "Fitness", "Beauty"]
    cat_weights = [0.22, 0.21, 0.18, 0.14, 0.13, 0.12]
    price_ranges = {
        "Electronics": (1200, 18000),
        "Apparel": (350, 3200),
        "Home & Kitchen": (400, 4500),
        "Books": (150, 900),
        "Fitness": (500, 5500),
        "Beauty": (200, 2200),
    }
    regions = ["North", "South", "East", "West", "Central"]

    # Assign each customer a realistic signup month across 2025
    signup_months = pd.date_range("2025-01-01", "2025-12-01", freq="MS")
    cust_signup = dict(zip(customer_ids, rng.choice(signup_months, size=n_customers)))

    chosen_customers = rng.choice(customer_ids, size=n_rows)
    order_dates = []
    for cid in chosen_customers:
        start = cust_signup[cid]
        days_offset = int(rng.integers(0, 365))
        dt = start + pd.Timedelta(days=days_offset)
        order_dates.append(min(dt, pd.Timestamp("2025-12-31")))

    chosen_categories = rng.choice(categories, size=n_rows, p=cat_weights)
    unit_prices = np.array(
        [round(float(rng.uniform(*price_ranges[c])), 2) for c in chosen_categories]
    )
    quantities = rng.integers(1, 6, size=n_rows)
    discounts = rng.choice([0.0, 0.05, 0.10, 0.15, 0.20], size=n_rows, p=[0.45, 0.20, 0.18, 0.12, 0.05])
    revenue = np.round(unit_prices * quantities * (1.0 - discounts), 2)

    df = pd.DataFrame(
        {
            "order_id": [f"ORD-{i:06d}" for i in range(1, n_rows + 1)],
            "customer_id": chosen_customers,
            "order_date": pd.to_datetime(order_dates),
            "region": rng.choice(regions, size=n_rows),
            "product_category": chosen_categories,
            "quantity": quantities,
            "unit_price": unit_prices,
            "discount_pct": discounts,
            "revenue": revenue,
        }
    )

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.sort_values("order_date").to_csv(out, index=False)
    print(f"Saved {len(df):,} rows to {out}")
    return df


if __name__ == "__main__":
    generate_retail_data()
