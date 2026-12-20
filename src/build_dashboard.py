"""Generate a Power BI-style Executive Overview dashboard image from retail CSV."""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import pandas as pd


def compute_rfm_segments(df: pd.DataFrame) -> pd.Series:
    ref_date = df["order_date"].max()
    rfm = df.groupby("customer_id").agg(
        recency=("order_date", lambda s: (ref_date - s.max()).days),
        frequency=("order_id", "nunique"),
        monetary=("revenue", "sum"),
    )
    r = pd.qcut(rfm["recency"].rank(method="first", ascending=False), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    f = pd.qcut(rfm["frequency"].rank(method="first", ascending=True), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    m = pd.qcut(rfm["monetary"].rank(method="first", ascending=True), 5, labels=[1, 2, 3, 4, 5]).astype(int)

    def label(row):
        rs, fs, ms = row["r"], row["f"], row["m"]
        if rs >= 4 and fs >= 4 and ms >= 4:
            return "Champions"
        if rs >= 3 and fs >= 3:
            return "Loyal"
        if rs >= 4 and fs <= 2:
            return "New / Promising"
        if rs <= 2 and fs >= 3:
            return "At Risk"
        if rs <= 2 and fs <= 2:
            return "Hibernating"
        return "Needs Attention"

    tmp = pd.DataFrame({"r": r, "f": f, "m": m})
    return tmp.apply(label, axis=1).value_counts()


def build_dashboard(
    csv_path: str = "data/retail_transactions.csv",
    out_path: str = "reports/powerbi_overview.png",
) -> None:
    df = pd.read_csv(csv_path, parse_dates=["order_date"])
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)

    total_rev = df["revenue"].sum()
    total_orders = df["order_id"].nunique()
    unique_cust = df["customer_id"].nunique()
    aov = total_rev / total_orders

    monthly = df.groupby("order_month")["revenue"].sum() / 1e6
    by_cat = df.groupby("product_category")["revenue"].sum().sort_values() / 1e6
    by_reg = df.groupby("region")["revenue"].sum().sort_values(ascending=False) / 1e6
    rfm_counts = compute_rfm_segments(df).sort_values()

    bg = "#f3f4f6"
    card_bg = "#ffffff"
    accent = "#1d4ed8"
    teal = "#0f766e"
    amber = "#d97706"

    fig = plt.figure(figsize=(16, 9.5), facecolor=bg)
    gs = gridspec.GridSpec(3, 4, height_ratios=[0.65, 2.2, 2.2], hspace=0.42, wspace=0.45)

    fig.suptitle(
        "Retail Executive Overview Dashboard — FY 2025",
        fontsize=20,
        fontweight="bold",
        color="#111827",
        y=0.96,
    )

    # Row 0: KPI Cards
    kpis = [
        ("TOTAL REVENUE", f"INR {total_rev / 1e6:.2f}M", accent),
        ("TOTAL ORDERS", f"{total_orders:,}", teal),
        ("UNIQUE CUSTOMERS", f"{unique_cust:,}", amber),
        ("AVG ORDER VALUE", f"INR {aov:,.0f}", "#6d28d9"),
    ]
    for idx, (label, value, color) in enumerate(kpis):
        ax = fig.add_subplot(gs[0, idx])
        ax.set_facecolor(card_bg)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor("#e5e7eb")
            spine.set_linewidth(1.2)
        ax.text(0.08, 0.68, label, fontsize=9, fontweight="bold", color="#6b7280", transform=ax.transAxes)
        ax.text(0.08, 0.25, value, fontsize=18, fontweight="bold", color=color, transform=ax.transAxes)

    # Row 1: Monthly Revenue Trend (cols 0-2) + Revenue by Region (col 3)
    ax_trend = fig.add_subplot(gs[1, :3])
    ax_trend.set_facecolor(card_bg)
    ax_trend.plot(monthly.index, monthly.values, color=accent, marker="o", linewidth=2.5)
    ax_trend.fill_between(monthly.index, monthly.values, color=accent, alpha=0.12)
    ax_trend.set_title("Monthly Revenue Trend (Millions INR)", fontsize=12, fontweight="bold", loc="left", pad=8)
    ax_trend.set_ylabel("INR (Millions)")
    ax_trend.tick_params(axis="x", rotation=30, labelsize=9)
    ax_trend.grid(axis="y", linestyle="--", alpha=0.4)

    ax_reg = fig.add_subplot(gs[1, 3])
    ax_reg.set_facecolor(card_bg)
    ax_reg.pie(
        by_reg.values,
        labels=by_reg.index,
        autopct="%1.1f%%",
        startangle=140,
        colors=["#1d4ed8", "#0f766e", "#d97706", "#6d28d9", "#64748b"],
        pctdistance=0.77,
        wedgeprops={"width": 0.45, "edgecolor": "white"},
        textprops={"fontsize": 9},
    )
    ax_reg.set_title("Revenue Share by Region", fontsize=12, fontweight="bold", pad=8)

    # Row 2: Revenue by Category (cols 0-1) + RFM Customer Segments (cols 2-3)
    ax_cat = fig.add_subplot(gs[2, :2])
    ax_cat.set_facecolor(card_bg)
    bars_c = ax_cat.barh(by_cat.index, by_cat.values, color=teal)
    ax_cat.set_title("Total Revenue by Product Category (Millions INR)", fontsize=12, fontweight="bold", loc="left", pad=8)
    ax_cat.grid(axis="x", linestyle="--", alpha=0.4)
    ax_cat.set_xlim(0, by_cat.max() * 1.18)
    for bar in bars_c:
        w = bar.get_width()
        ax_cat.text(w + 0.6, bar.get_y() + bar.get_height() / 2, f"{w:.1f}M", va="center", fontsize=9)

    ax_rfm = fig.add_subplot(gs[2, 2:])
    ax_rfm.set_facecolor(card_bg)
    bars_r = ax_rfm.barh(rfm_counts.index, rfm_counts.values, color=amber)
    ax_rfm.set_title("Customer Count by RFM Segment", fontsize=12, fontweight="bold", loc="left", pad=8)
    ax_rfm.grid(axis="x", linestyle="--", alpha=0.4)
    ax_rfm.set_xlim(0, rfm_counts.max() * 1.15)
    for bar in bars_r:
        w = bar.get_width()
        ax_rfm.text(w + 15, bar.get_y() + bar.get_height() / 2, f"{int(w):,}", va="center", fontsize=9)

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.subplots_adjust(left=0.105, right=0.96, top=0.89, bottom=0.08)
    plt.savefig(out, dpi=220, facecolor=bg)
    plt.close()
    print(f"Saved dashboard to {out}")


if __name__ == "__main__":
    build_dashboard()
