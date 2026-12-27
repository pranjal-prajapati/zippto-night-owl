import pandas as pd
import numpy as np
from pathlib import Path

base = Path("data/processed")

orders = pd.read_csv(base / "orders_clean.csv")

orders["order_date_ist"] = pd.to_datetime(
    orders["order_date_ist"]
)

# Refund mapping
refunds = orders[orders["status"] == "REFUNDED"].copy()

refunds["original_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

refund_map = refunds.groupby("original_id")["gmv"].sum()

# Delivered orders since launch
df = orders[
    (orders["status"] == "DELIVERED") &
    (orders["order_date_ist"] >= "2026-09-28")
].copy()

df["hour_band"] = np.where(
    df["order_hour_ist"] < 4, "Night", "Day"
)

df["refund_gmv"] = df["order_id"].map(refund_map).fillna(0)

df["net_gmv"] = df["gmv"] + df["refund_gmv"]

# Financial calculations
df["net_revenue"] = (
    (df["net_gmv"] - df["discount"]) * 0.22
    + df["delivery_fee"]
)

df["rider_cost"] = np.select(
    [
        df["order_hour_ist"] < 4,
        df["order_hour_ist"] < 6,
        df["order_hour_ist"] < 22
    ],
    [58, 42, 34],
    default=42
)

df["packaging_cost"] = 7

df["variable_cm"] = (
    df["net_revenue"]
    - df["rider_cost"]
    - df["packaging_cost"]
)

df["on_time"] = (
    df["delivered_minutes"] <= df["promised_minutes"]
).astype(int)

# Dashboard summary
summary = df.groupby(
    ["order_date_ist", "city_clean",
     "hour_band", "order_hour_ist"]
).agg(
    total_orders=("order_id", "count"),
    gross_gmv=("gmv", "sum"),
    net_gmv=("net_gmv", "sum"),
    refund_gmv=("refund_gmv", "sum"),
    net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    variable_cm=("variable_cm", "sum"),
    on_time_orders=("on_time", "sum"),
    delivery_minutes=("delivered_minutes", "sum")
).reset_index()

summary.to_csv(
    base / "dashboard_summary.csv", index=False
)

print("Dashboard data prepared successfully")
print("Total orders:", summary["total_orders"].sum())
print("Net GMV:", round(summary["net_gmv"].sum(), 2))
print("Summary rows:", len(summary))

# Cancellation summary
operations = orders[
    orders["order_date_ist"] >= "2026-09-28"
].copy()

operations["hour_band"] = np.where(
    operations["order_hour_ist"] < 4,
    "Night", "Day"
)

operations = operations[
    operations["status"].isin(
        ["DELIVERED", "CANCELLED"]
    )
].copy()

operations["cancelled"] = (
    operations["status"] == "CANCELLED"
).astype(int)

ops_summary = operations.groupby(
    ["order_date_ist", "city_clean", "hour_band"]
).agg(
    total_attempts=("order_id", "count"),
    cancelled_orders=("cancelled", "sum")
).reset_index()

ops_summary.to_csv(
    base / "dashboard_operations.csv",
    index=False
)

print("Operations data prepared successfully")

print("Cancellation rate:", round(
    ops_summary["cancelled_orders"].sum()
    / ops_summary["total_attempts"].sum() * 100, 2
))

# Night customer repeat rate
night = df[df["hour_band"] == "Night"].copy()

repeat_rows = []

city_groups = ["All"] + sorted(
    night["city_clean"].unique()
)

for city in city_groups:

    if city == "All":
        selected = night
    else:
        selected = night[
            night["city_clean"] == city
        ]

    counts = selected.groupby("customer_id")[
        "order_id"
    ].count()

    total = len(counts)
    repeat = (counts >= 2).sum()

    repeat_rows.append({
        "city": city,
        "total_customers": total,
        "repeat_customers": repeat,
        "repeat_rate": repeat / total * 100
        if total else 0
    })

repeat_summary = pd.DataFrame(repeat_rows)

repeat_summary.to_csv(
    base / "dashboard_repeat.csv",
    index=False
)

print("\n--- NIGHT REPEAT RATE ---")
print(repeat_summary.to_string(index=False))