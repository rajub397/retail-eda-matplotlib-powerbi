"""Produce high-resolution Matplotlib/Seaborn visual reports for retail EDA."""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


def load_data(csv_path: str = "data/retail_transactions.csv") -> pd.DataFrame:
    df = pd.read_csv(csv_path, parse_dates=["order_date"])
    df["order_month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    return df


def plot_cohort_retention(df: pd.DataFrame, out_dir: Path) -> None:
    cohort = df.groupby("customer_id")["order_month"].transform("min")
    df_c = df.assign(cohort_month=cohort)
    df_c["cohort_index"] = (
        (df_c["order_month"].dt.year - df_c["cohort_month"].dt.year) * 12
        + (df_c["order_month"].dt.month - df_c["cohort_month"].dt.month)
        + 1
    )

    cohort_counts = (
        df_c.groupby(["cohort_month", "cohort_index"])["customer_id"]
        .nunique()
        .unstack(fill_value=0)
    )
    retention = cohort_counts.divide(cohort_counts.iloc[:, 0], axis=0) * 100
    retention.index = retention.index.strftime("%Y-%m")

    plt.figure(figsize=(11, 7))
    sns.heatmap(
        retention,
        annot=True,
        fmt=".0f",
        cmap="YlGnBu",
        vmin=0,
        vmax=100,
        linewidths=0.5,
        cbar_kws={"label": "Retention (%)"},
    )
    plt.title("Monthly Customer Cohort Retention (%)", fontsize=14, fontweight="bold", pad=12)
    plt.xlabel("Months Since First Purchase")
    plt.ylabel("Cohort Month")
    plt.tight_layout()
    plt.savefig(out_dir / "cohort_retention_heatmap.png", dpi=300)
    plt.close()


def plot_revenue_boxplot(df: pd.DataFrame, out_dir: Path) -> None:
    order = (
        df.groupby("product_category")["revenue"]
        .median()
        .sort_values(ascending=False)
        .index
    )
    plt.figure(figsize=(10, 6))
    sns.boxplot(
        data=df,
        x="product_category",
        y="revenue",
        order=order,
        palette="viridis",
        showfliers=False,
    )
    plt.title("Order Revenue Distribution by Product Category (Outliers Hidden)", fontsize=13, fontweight="bold", pad=12)
    plt.xlabel("Product Category")
    plt.ylabel("Order Revenue (INR)")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(out_dir / "revenue_boxplot.png", dpi=300)
    plt.close()


def plot_category_pareto(df: pd.DataFrame, out_dir: Path) -> None:
    cat_rev = (
        df.groupby("product_category")["revenue"]
        .sum()
        .sort_values(ascending=False)
    )
    cum_pct = cat_rev.cumsum() / cat_rev.sum() * 100

    fig, ax1 = plt.subplots(figsize=(10, 6))
    bars = ax1.bar(cat_rev.index, cat_rev.values / 1e6, color="#2b6cb0")
    ax1.set_ylabel("Total Revenue (Millions INR)", color="#2b6cb0", fontweight="bold")
    ax1.set_xlabel("Product Category")
    ax1.tick_params(axis="x", rotation=20)

    for bar in bars:
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.3, f"{h:.1f}M", ha="center", va="bottom", fontsize=9)

    ax2 = ax1.twinx()
    ax2.plot(cat_rev.index, cum_pct.values, color="#d97706", marker="o", linewidth=2)
    ax2.axhline(80, color="red", linestyle="--", linewidth=1, alpha=0.7)
    ax2.set_ylabel("Cumulative Revenue (%)", color="#d97706", fontweight="bold")
    ax2.set_ylim(0, 108)

    plt.title("Category Revenue Pareto Chart (80/20 Analysis)", fontsize=13, fontweight="bold", pad=12)
    fig.tight_layout()
    plt.savefig(out_dir / "category_pareto_chart.png", dpi=300)
    plt.close()


def main() -> None:
    sns.set_theme(style="whitegrid")
    out_dir = Path("reports/figures")
    out_dir.mkdir(parents=True, exist_ok=True)
    df = load_data()
    plot_cohort_retention(df, out_dir)
    plot_revenue_boxplot(df, out_dir)
    plot_category_pareto(df, out_dir)
    print(f"Generated 3 charts in {out_dir}")


if __name__ == "__main__":
    main()
