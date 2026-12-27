import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

orders = pd.read_csv("data/processed/orders_clean.csv")

print(orders.shape)

# Separate delivered orders

delivered = orders[orders['status'] == 'DELIVERED']

print("Total delivered orders:", len(delivered))

sns.set_theme(style='whitegrid')

# Hourly Order Volume (IST)

hourly = delivered.groupby('order_hour_ist')['order_id'].nunique().reindex(range(24), fill_value=0).reset_index()

plt.figure(figsize=(10, 4))

sns.barplot(data=hourly, x='order_hour_ist', y='order_id', color='#0f294a')

plt.title('Order Volume by Hour of Day (IST)')
plt.xlabel('Hour of Day (IST)')
plt.ylabel('Unique Orders')
plt.tight_layout()

plt.savefig('dashboard/screenshots/eda_hourly_orders.png', dpi=150)

plt.show()
# Insight: Order demand peaks at 7 PM and declines
# from midnight to 3 AM, with no delivered orders at 4 AM or 5 AM.

# Check missing hours

print("\n=== MISSING HOURS CHECK ===")

print(delivered['order_hour_ist'].value_counts().reindex(range(24), fill_value=0).sort_index())

# Order Value Distribution

plt.figure(figsize=(10, 4))

sns.histplot(data=delivered, x='gmv', bins=30, color='#0f294a')
plt.axvline(delivered['gmv'].mean(), color='red', linestyle='--', label='AOV')
plt.legend()
plt.title('Order Value Distribution')
plt.xlabel('Order Value (INR)')
plt.ylabel('Number of Orders')
plt.tight_layout()

plt.savefig('dashboard/screenshots/eda_order_value.png', dpi=150)

plt.show()

# Order Value Statistics

print("\n=== ORDER VALUE STATISTICS ===")

print("Mean:", delivered['gmv'].mean())
print("Median:", delivered['gmv'].median())
print("P90:", delivered['gmv'].quantile(0.90))
# Insight: Order values are right-skewed, with an average
# of INR 566.69 and 90% of orders valued at INR 914.75 or below.

# Delivery Time Distribution

plt.figure(figsize=(10, 4))

sns.histplot(data=delivered, x='delivered_minutes', bins=25, color='#0f294a')

plt.title('Delivery Time Distribution')
plt.xlabel('Delivery Time (Minutes)')
plt.ylabel('Number of Orders')
plt.tight_layout()

plt.savefig('dashboard/screenshots/eda_delivery_time.png', dpi=150)

plt.show()

# Delivery Time Statistics

print("\n=== DELIVERY TIME STATISTICS ===")

print("Mean:", delivered['delivered_minutes'].mean())
print("Median:", delivered['delivered_minutes'].median())
print("P90:", delivered['delivered_minutes'].quantile(0.90))
# Insight: The average delivery time is 9.44 minutes,
# with 90% of orders delivered within 14 minutes.

# Discount Amount Distribution

plt.figure(figsize=(10, 4))

sns.histplot(data=delivered, x='discount', bins=20, color='#0f294a')

plt.title('Discount Amount Distribution')
plt.xlabel('Discount Amount (INR)')
plt.ylabel('Number of Orders')
plt.tight_layout()

plt.savefig('dashboard/screenshots/eda_discount.png', dpi=150)

plt.show()

# Discount Statistics

print("\n=== DISCOUNT STATISTICS ===")

print("Mean:", delivered['discount'].mean())
print("Median:", delivered['discount'].median())
print("P90:", delivered['discount'].quantile(0.90))
print("Zero discount orders:", (delivered['discount'] == 0).sum())
# Insight: Approximately 82% of delivered orders have no
# discount, while the average discount is INR 11.70.

# Cancellation and Refund Rates

status_rate = orders['status'].value_counts(normalize=True) * 100

plt.figure(figsize=(8, 4))

ax = status_rate.plot(kind='bar', color='#0f294a')
ax.bar_label(ax.containers[0], fmt='%.2f%%')

plt.title('Order Status Distribution (%)')
plt.xlabel('Order Status')
plt.ylabel('Percentage')
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig('dashboard/screenshots/eda_order_status.png', dpi=150)

plt.show()

print(status_rate)
# Insight: Delivered records account for 94.44% of all
# cleaned records, while refunds and cancellations account
# for 2.98% and 2.58%, respectively.

# Separate Night Owl orders since launch

night = delivered[
    (delivered['is_night_owl'] == True) &
    (delivered['order_date_ist'] >= '2026-09-28')
].copy()

night['order_date_ist'] = pd.to_datetime(night['order_date_ist'])

night['day_type'] = np.where(
    night['order_date_ist'].dt.day_of_week >= 5,
    'Weekend', 'Weekday'
)

print(night['day_type'].value_counts())

# Average daily night orders

daily_night = night.groupby('order_date_ist').size()

daily_night = daily_night.reindex(
    pd.date_range('2026-09-28', orders['order_date_ist'].max()),
    fill_value=0
)

day_type = np.where(daily_night.index.day_of_week >= 5,
                    'Weekend', 'Weekday')

avg_night = daily_night.groupby(day_type).mean()

print("\n=== AVERAGE DAILY NIGHT ORDERS ===")
print(avg_night)

# Weekday vs Weekend Night Owl Demand

plt.figure(figsize=(8, 4))

ax = avg_night.plot(kind='bar', color='#0f294a')
ax.bar_label(ax.containers[0], fmt='%.2f')

plt.title('Weekday vs Weekend Night Owl Demand')
plt.xlabel('Day Type')
plt.ylabel('Average Daily Night Orders')
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig('dashboard/screenshots/eda_weekday_weekend.png', dpi=150)

plt.show()
# Insight: Average daily night demand is nearly identical
# on weekdays (524.20) and weekends (523.44).

# City-wise Night Owl Performance

city_orders = night.groupby('city_clean')['order_id'].nunique().sort_values(ascending=False)

plt.figure(figsize=(8, 4))

ax = city_orders.plot(kind='bar', color='#0f294a')
ax.bar_label(ax.containers[0])

plt.title('City-wise Night Owl Order Volume')
plt.xlabel('City')
plt.ylabel('Total Night Orders')
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig('dashboard/screenshots/eda_city_orders.png', dpi=150)

plt.show()

print(city_orders)
# Insight: Bengaluru leads Night Owl demand with 10,070 orders,
# while Bengaluru and Mumbai together contribute nearly 65% of night orders.

# Customer Retention Analysis

launch_orders = delivered[
    delivered['order_date_ist'] >= '2026-09-28'
].copy()

customer_orders = launch_orders.groupby('customer_id').agg(
    total_orders=('order_id', 'nunique'),
    night_orders=('is_night_owl', 'sum')
)

print(customer_orders.head())

# Customer classification

customer_orders['customer_type'] = np.where(
    customer_orders['night_orders'] > 0,
    'Night Owl', 'Daytime Only'
)

customer_orders['is_repeat'] = customer_orders['total_orders'] >= 2

repeat_rate = customer_orders.groupby('customer_type')['is_repeat'].mean() * 100

print("\n=== CUSTOMER REPEAT RATE ===")
print(repeat_rate)

# Customer Retention Comparison

plt.figure(figsize=(8, 4))

ax = repeat_rate.plot(kind='bar', color='#0f294a')
ax.bar_label(ax.containers[0], fmt='%.2f%%')

plt.title('Customer Repeat Rate Comparison')
plt.xlabel('Customer Type')
plt.ylabel('Repeat Rate (%)')
plt.ylim(0, 110)
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig('dashboard/screenshots/eda_customer_retention.png', dpi=150)

plt.show()

# Insight: Night Owl customers show a higher observed
# repeat rate (97.97%) than daytime-only customers (80.14%).

print("\n--- Q2: NET GMV BY CITY ---")

net_gmv = orders[
    (orders["order_date_ist"] >= "2026-09-28") &
    (orders["status"].isin(["DELIVERED", "REFUNDED"]))
]

print(net_gmv.groupby("city_clean")["gmv"]
      .sum().round(2).sort_values(ascending=False))

print("\n--- REFUND ID SAMPLE ---")

refunds = orders[orders["status"] == "REFUNDED"]

print(refunds[["order_id", "order_date_ist", "gmv"]].head(10))

refunds = refunds.copy()

refunds["original_order_id"] = refunds["order_id"].str.replace(
    "-R", "", regex=False
)

refund_mapping = refunds.merge(
    delivered[["order_id", "city_clean", "order_date_ist"]],
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    validate="many_to_one"
)

print("\n--- REFUND MAPPING ---")
print("Total refunds:", len(refunds))
print("Matched:", refund_mapping["order_id_original"].notna().sum())
print("Unmatched:", refund_mapping["order_id_original"].isna().sum())

print("\n--- REFUND DATE VERIFICATION ---")

pre_launch_refunds = refund_mapping[
    (refund_mapping["order_date_ist_refund"] >= "2026-09-28") &
    (refund_mapping["order_date_ist_original"] < "2026-09-28")
]

print("Pre-launch order refunds:", len(pre_launch_refunds))
print("Refund GMV:", pre_launch_refunds["gmv"].sum())

launch_delivered = delivered[
    delivered["order_date_ist"] >= "2026-09-28"
]

launch_refunds = refund_mapping[
    refund_mapping["order_date_ist_original"] >= "2026-09-28"
]

gross_gmv = launch_delivered.groupby("city_clean")["gmv"].sum()

refund_gmv = launch_refunds.groupby("city_clean_original")["gmv"].sum()

net_gmv = gross_gmv.add(refund_gmv, fill_value=0)

print("\n--- CORRECTED NET GMV BY CITY ---")
print(net_gmv.round(2).sort_values(ascending=False))

print("\n--- Q3: NIGHT ORDER SHARE ---")

night_share = launch_delivered["is_night_owl"].mean() * 100

print(round(night_share, 2))

print("\n--- Q4: AVERAGE ORDER VALUE ---")

print(launch_delivered.groupby("is_night_owl")["gmv"]
      .mean().round(2))

print("\n--- Q5: ON-TIME DELIVERY ---")

launch_delivered = launch_delivered.copy()

launch_delivered["on_time"] = (
    launch_delivered["delivered_minutes"] <=
    launch_delivered["promised_minutes"]
)

print((launch_delivered.groupby("is_night_owl")["on_time"]
       .mean() * 100).round(2))

print("\n--- Q6: CONTRIBUTION MARGIN ---")

rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")

cm = launch_delivered.merge(
    rider_cost,
    left_on="order_hour_ist",
    right_on="hour"
)

cm["contribution"] = (
    (cm["gmv"] - cm["discount"]) * 0.22
    + cm["delivery_fee"]
    - cm["rider_cost_per_order"] - 7
)

summary = cm.groupby("is_night_owl")["contribution"].agg(
    ["sum", "count"]
)

summary.loc[True, "sum"] -= 2097600

print((summary["sum"] / summary["count"]).round(2))

print("\n--- Q7: CITY-WISE NIGHT CM ---")

stores = pd.read_csv("data/raw/stores.csv")

night_cm = cm[cm["is_night_owl"] == True]

city_cm = night_cm.groupby("city_clean")["contribution"].agg(
    ["sum", "count"]
)

night_stores = stores[stores["night_enabled"] == True]

fixed_cost = night_stores.groupby("city").size() * 57 * 2300

city_cm["cm_per_order"] = (
    (city_cm["sum"] - fixed_cost) / city_cm["count"]
)

print(city_cm["cm_per_order"].round(2).sort_values())

print("\n--- Q8: NIGHT REPEAT RATE ---")

night_orders = launch_delivered[
    launch_delivered["is_night_owl"] == True
]

customer_night = night_orders.groupby("customer_id").size()

print("Total night customers:", len(customer_night))
print("Repeat customers:", (customer_night >= 2).sum())
print("Repeat rate:", round((customer_night >= 2).mean() * 100, 2))

print("\n--- Q9: REFUND RATE ---")

refund_check = launch_delivered.merge(
    refunds[["original_order_id", "gmv"]],
    left_on="order_id",
    right_on="original_order_id",
    how="left",
    suffixes=("", "_refund")
)

gross = refund_check.groupby("is_night_owl")["gmv"].sum()

refunded = refund_check.groupby("is_night_owl")["gmv_refund"].sum().abs()

print((refunded / gross * 100).round(2))

print("\n--- Q12: EXPERIMENT ANALYSIS ---")

experiment = pd.read_csv("data/raw/experiment_assignment.csv")

night_count = night_orders.groupby("customer_id").size()

experiment["night_orders"] = (
    experiment["customer_id"].map(night_count).fillna(0)
)

result = experiment.groupby("experiment_group")["night_orders"].mean()

print(result.round(4))

control = result["control"]
treatment = result["free_delivery"]

lift = (treatment - control) / control * 100

print("Lift percentage:", round(lift, 2))