import pandas as pd
import numpy as np
import json

orders = pd.read_csv("data/processed/orders_clean.csv")
stores = pd.read_csv("data/raw/stores.csv")
rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")

with open("data/raw/cost_sheet.json") as file:
    costs = json.load(file)

print("Datasets loaded successfully")
print(costs)

delivered = orders[
    (orders["status"] == "DELIVERED") &
    (orders["order_date_ist"] >= "2026-09-28")
].copy()

delivered = delivered.merge(
    rider_cost,
    left_on="order_hour_ist",
    right_on="hour",
    how="left",
    validate="many_to_one"
)

print("\n--- UNIT ECONOMICS DATA ---")
print("Total delivered orders:", len(delivered))
print("Missing rider costs:",
      delivered["rider_cost_per_order"].isna().sum())

delivered["net_revenue"] = (
    (delivered["gmv"] - delivered["discount"])
    * costs["gross_margin_on_goods"]
    + delivered["delivery_fee"]
)

delivered["packaging_cost"] = costs["packaging_cost_per_order"]

delivered["variable_cm"] = (
    delivered["net_revenue"]
    - delivered["rider_cost_per_order"]
    - delivered["packaging_cost"]
)

print("\n--- PER-ORDER UNIT ECONOMICS ---")

print(delivered[["order_id", "net_revenue",
                 "rider_cost_per_order", "packaging_cost",
                 "variable_cm"]].head().round(2))

refunds = orders[orders["status"] == "REFUNDED"].copy()

refunds["original_order_id"] = refunds["order_id"].str.replace(
    "-R", "", regex=False
)

delivered["refund_gmv"] = delivered["order_id"].map(
    refunds.groupby("original_order_id")["gmv"].sum()
).fillna(0).abs()

print("\n--- REFUND SUMMARY ---")

print(delivered.groupby("is_night_owl")["refund_gmv"]
      .sum().round(2))

delivered["refund_impact"] = (
    delivered["refund_gmv"] * costs["gross_margin_on_goods"]
)

delivered["adjusted_net_revenue"] = (
    delivered["net_revenue"] - delivered["refund_impact"]
)

delivered["adjusted_variable_cm"] = (
    delivered["variable_cm"] - delivered["refund_impact"]
)

print("\n--- REFUND ADJUSTED CM ---")

print(delivered.groupby("is_night_owl")[
    ["refund_impact", "adjusted_variable_cm"]
].sum().round(2))

night_stores = stores[stores["night_enabled"] == True]

calendar_nights = (
    pd.to_datetime(orders["order_date_ist"]).max()
    - pd.Timestamp("2026-09-28")
).days + 1

fixed_cost = (
    len(night_stores) * calendar_nights
    * costs["night_store_cost_per_store_per_night_inr"]
)

print("\n--- NIGHT STORE FIXED COST ---")
print("Night-enabled stores:", len(night_stores))
print("Calendar nights:", calendar_nights)
print("Total fixed cost:", fixed_cost)

pnl = delivered.groupby("is_night_owl").agg(
    total_orders=("order_id", "count"),
    gross_gmv=("gmv", "sum"),
    discounts=("discount", "sum"),
    refunds=("refund_gmv", "sum"),
    net_revenue=("adjusted_net_revenue", "sum"),
    rider_cost=("rider_cost_per_order", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    variable_cm=("adjusted_variable_cm", "sum")
)

pnl["fixed_cost"] = 0.0
pnl.loc[True, "fixed_cost"] = fixed_cost

pnl["final_cm"] = pnl["variable_cm"] - pnl["fixed_cost"]

pnl["cm_per_order"] = pnl["final_cm"] / pnl["total_orders"]

pnl["cm_percentage"] = (
    pnl["final_cm"] / pnl["net_revenue"] * 100
)

pnl.index = ["Day", "Night"]

print("\n--- DAY VS NIGHT P&L ---")
print(pnl.T.round(2))

night = delivered[delivered["is_night_owl"] == True]

city_pnl = night.groupby("city_clean").agg(
    total_orders=("order_id", "count"),
    net_revenue=("adjusted_net_revenue", "sum"),
    variable_cm=("adjusted_variable_cm", "sum")
)

city_pnl["fixed_cost"] = (
    night_stores.groupby("city").size()
    * calendar_nights
    * costs["night_store_cost_per_store_per_night_inr"]
)

city_pnl["final_cm"] = (
    city_pnl["variable_cm"] - city_pnl["fixed_cost"]
)

city_pnl["cm_per_order"] = (
    city_pnl["final_cm"] / city_pnl["total_orders"]
)

city_pnl["cm_percentage"] = (
    city_pnl["final_cm"] / city_pnl["net_revenue"] * 100
)

print("\n--- CITY-WISE NIGHT P&L ---")
print(city_pnl.sort_values("cm_per_order").round(2).to_string())

city_pnl["variable_cm_per_order"] = (
    city_pnl["variable_cm"] / city_pnl["total_orders"]
)

city_pnl["break_even_orders"] = np.ceil(
    city_pnl["fixed_cost"] / city_pnl["variable_cm_per_order"]
).where(city_pnl["variable_cm_per_order"] > 0)

city_pnl["extra_orders_needed"] = (
    city_pnl["break_even_orders"] - city_pnl["total_orders"]
).clip(lower=0)

print("\n--- CITY-WISE BREAK-EVEN ANALYSIS ---")

print(city_pnl[["total_orders", "variable_cm_per_order",
                "break_even_orders", "extra_orders_needed"]]
      .round(2).to_string())

day = delivered[delivered["is_night_owl"] == False]

day_pnl = day.groupby("city_clean").agg(
    total_orders=("order_id", "count"),
    net_revenue=("adjusted_net_revenue", "sum"),
    final_cm=("adjusted_variable_cm", "sum")
)

day_pnl["cm_per_order"] = (
    day_pnl["final_cm"] / day_pnl["total_orders"]
)

day_pnl["cm_percentage"] = (
    day_pnl["final_cm"] / day_pnl["net_revenue"] * 100
)

print("\n--- CITY-WISE DAYTIME P&L ---")
print(day_pnl.round(2).to_string())

per_order_pnl = pnl[[
    "gross_gmv", "discounts", "refunds",
    "net_revenue", "rider_cost", "packaging_cost",
    "fixed_cost", "final_cm"
]].div(pnl["total_orders"], axis=0)

per_order_pnl["cm_percentage"] = pnl["cm_percentage"]

print("\n--- FINAL PER-ORDER P&L ---")
print(per_order_pnl.T.round(2))

pnl.round(2).to_csv("data/processed/day_night_pnl.csv")

per_order_pnl.round(2).to_csv(
    "data/processed/per_order_pnl.csv"
)

city_pnl.round(2).to_csv(
    "data/processed/city_night_pnl.csv"
)

day_pnl.round(2).to_csv(
    "data/processed/city_day_pnl.csv"
)

print("\nFinancial results exported successfully")

from scipy import stats

experiment = pd.read_csv("data/raw/experiment_assignment.csv")

print("\n--- EXPERIMENT GROUP SUMMARY ---")
print(experiment["experiment_group"].value_counts())
print("Total assigned users:", len(experiment))

n_control = (experiment["experiment_group"] == "control").sum()

n_treatment = (experiment["experiment_group"] == "free_delivery").sum()

# Sample Ratio Mismatch (SRM) Chi-Square check
observed_split = [n_control, n_treatment]

expected_split = [sum(observed_split) * 0.5,
                  sum(observed_split) * 0.5]

chi2_stat, srm_p = stats.chisquare(
    observed_split, expected_split
)

print("\n--- SRM TEST ---")
print(f"SRM p-value: {srm_p:.4f}")

customers = pd.read_csv("data/raw/customers.csv")

experiment = experiment.merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    how="left",
    validate="one_to_one"
)

city_balance = pd.crosstab(
    experiment["city"],
    experiment["experiment_group"],
    normalize="columns"
) * 100

print("\n--- EXPERIMENT CITY BALANCE ---")
print(city_balance.round(2))

pre_orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["order_date_ist"] < "2026-09-28")
]

prior_count = pre_orders.groupby("customer_id").size()

experiment["prior_orders"] = experiment["customer_id"].map(
    prior_count
).fillna(0)

print("\n--- PRE-EXPERIMENT ORDER BALANCE ---")

print(experiment.groupby("experiment_group")["prior_orders"]
      .agg(["count", "sum", "mean"]).round(4))

night_count = night.groupby("customer_id").size()

experiment["night_orders"] = experiment["customer_id"].map(
    night_count
).fillna(0)

experiment["converted"] = experiment["night_orders"] > 0

ab_summary = experiment.groupby("experiment_group").agg(
    assigned_users=("customer_id", "count"),
    converted_users=("converted", "sum"),
    total_orders=("night_orders", "sum"),
    orders_per_user=("night_orders", "mean"),
    conversion_rate=("converted", "mean")
)

ab_summary["conversion_rate"] *= 100

print("\n--- A/B EXPERIMENT PERFORMANCE ---")
print(ab_summary.round(4).to_string())

control = ab_summary.loc["control"]
treatment = ab_summary.loc["free_delivery"]

conversion_lift = (
    (treatment["conversion_rate"] - control["conversion_rate"])
    / control["conversion_rate"] * 100
)

frequency_lift = (
    (treatment["orders_per_user"] - control["orders_per_user"])
    / control["orders_per_user"] * 100
)

print("\n--- EXPERIMENT LIFT ---")
print("Conversion lift (%):", round(conversion_lift, 2))
print("Order frequency lift (%):", round(frequency_lift, 2))

from statsmodels.stats.proportion import proportions_ztest

converted_users = [
    treatment["converted_users"],
    control["converted_users"]
]

assigned_users = [
    n_treatment,
    n_control
]

z_stat, conversion_p = proportions_ztest(
    converted_users, assigned_users
)

print("\n--- CONVERSION Z-TEST ---")
print("Z-statistic:", round(z_stat, 4))
print("P-value:", round(conversion_p, 4))

p_t = treatment["conversion_rate"] / 100
p_c = control["conversion_rate"] / 100

difference = p_t - p_c

se = np.sqrt(
    p_t * (1 - p_t) / n_treatment
    + p_c * (1 - p_c) / n_control
)

ci_lower = (difference - 1.96 * se) * 100
ci_upper = (difference + 1.96 * se) * 100

print("\n--- CONVERSION 95% CI ---")
print("Difference (pp):", round(difference * 100, 4))
print("Lower CI:", round(ci_lower, 4))
print("Upper CI:", round(ci_upper, 4))

control_frequency = experiment[
    experiment["experiment_group"] == "control"
]["night_orders"]

treatment_frequency = experiment[
    experiment["experiment_group"] == "free_delivery"
]["night_orders"]

t_stat, frequency_p = stats.ttest_ind(
    treatment_frequency,
    control_frequency,
    equal_var=False
)

print("\n--- ORDER FREQUENCY WELCH T-TEST ---")
print("T-statistic:", round(t_stat, 4))
print("P-value:", frequency_p)

frequency_test = stats.ttest_ind(
    treatment_frequency,
    control_frequency,
    equal_var=False
)

frequency_ci = frequency_test.confidence_interval(
    confidence_level=0.95
)

print("\n--- ORDER FREQUENCY 95% CI ---")

print("Mean difference:",
      round(treatment_frequency.mean()
            - control_frequency.mean(), 4))

print("Lower CI:", round(frequency_ci.low, 4))
print("Upper CI:", round(frequency_ci.high, 4))

ab_orders = night.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

aov_summary = ab_orders.groupby("experiment_group")["gmv"].mean()

aov_lift = (
    (aov_summary["free_delivery"] - aov_summary["control"])
    / aov_summary["control"] * 100
)

print("\n--- EXPERIMENT AOV ---")
print(aov_summary.round(2))
print("AOV lift (%):", round(aov_lift, 2))

customer_aov = ab_orders.groupby(
    ["customer_id", "experiment_group"]
)["gmv"].mean().reset_index()

control_aov = customer_aov[
    customer_aov["experiment_group"] == "control"
]["gmv"]

treatment_aov = customer_aov[
    customer_aov["experiment_group"] == "free_delivery"
]["gmv"]

t_stat, p_val = stats.ttest_ind(
    treatment_aov, control_aov, equal_var=False
)

print("\n--- AOV WELCH T-TEST ---")
print("Control customer AOV:", round(control_aov.mean(), 2))
print("Treatment customer AOV:", round(treatment_aov.mean(), 2))
print(f"AOV Welch t-test p-value: {p_val:.4f}")

aov_test = stats.ttest_ind(
    treatment_aov,
    control_aov,
    equal_var=False
)

aov_ci = aov_test.confidence_interval(
    confidence_level=0.95
)

print("\n--- AOV 95% CI ---")

print("Mean difference:",
      round(treatment_aov.mean() - control_aov.mean(), 2))

print("Lower CI:", round(aov_ci.low, 2))
print("Upper CI:", round(aov_ci.high, 2))

customer_cm = ab_orders.groupby("customer_id")[
    "adjusted_variable_cm"
].sum()

experiment["cm_per_user"] = experiment["customer_id"].map(
    customer_cm
).fillna(0)

cm_summary = experiment.groupby("experiment_group")[
    "cm_per_user"
].mean()

cm_lift = (
    (cm_summary["free_delivery"] - cm_summary["control"])
    / cm_summary["control"] * 100
)

print("\n--- EXPERIMENT CM PER USER ---")
print(cm_summary.round(2))
print("CM lift (%):", round(cm_lift, 2))

control_cm = experiment[
    experiment["experiment_group"] == "control"
]["cm_per_user"]

treatment_cm = experiment[
    experiment["experiment_group"] == "free_delivery"
]["cm_per_user"]

t_stat, cm_p = stats.ttest_ind(
    treatment_cm, control_cm, equal_var=False
)

print("\n--- CM PER USER WELCH T-TEST ---")
print("T-statistic:", round(t_stat, 4))
print("P-value:", cm_p)

cm_test = stats.ttest_ind(
    treatment_cm,
    control_cm,
    equal_var=False
)

cm_ci = cm_test.confidence_interval(
    confidence_level=0.95
)

print("\n--- CM PER USER 95% CI ---")

print("Mean difference:",
      round(treatment_cm.mean() - control_cm.mean(), 2))

print("Lower CI:", round(cm_ci.low, 2))
print("Upper CI:", round(cm_ci.high, 2))

import matplotlib.pyplot as plt

ab_orders["week"] = (
    (pd.to_datetime(ab_orders["order_date_ist"])
     - pd.Timestamp("2026-09-28")).dt.days // 7
) + 1

weekly = ab_orders.groupby(
    ["week", "experiment_group"]
).size().unstack(fill_value=0)

weekly["control"] = weekly["control"] / n_control
weekly["free_delivery"] = weekly["free_delivery"] / n_treatment

weekly["lift_percentage"] = (
    (weekly["free_delivery"] - weekly["control"])
    / weekly["control"] * 100
)

print("\n--- WEEKLY NOVELTY EFFECT ---")
print(weekly.round(4))

plt.plot(weekly.index, weekly["lift_percentage"],
         marker="o", color="#0f294a")

plt.axhline(0, color="gray", linestyle="--")
plt.title("Weekly Order Frequency Lift")
plt.xlabel("Experiment Week")
plt.ylabel("Lift (%)")
plt.xticks(weekly.index)
plt.tight_layout()
plt.savefig("dashboard/screenshots/ab_weekly_novelty.png", dpi=150)
plt.show()

final_ab = pd.DataFrame({
    "metric": [
        "Conversion Rate (%)",
        "Orders per User",
        "Customer AOV",
        "Variable CM per User"
    ],
    "control": [
        control["conversion_rate"],
        control_frequency.mean(),
        control_aov.mean(),
        control_cm.mean()
    ],
    "treatment": [
        treatment["conversion_rate"],
        treatment_frequency.mean(),
        treatment_aov.mean(),
        treatment_cm.mean()
    ],
    "p_value": [
        conversion_p, frequency_p, p_val, cm_p
    ],
    "ci_lower": [
        ci_lower, frequency_ci.low,
        aov_ci.low, cm_ci.low
    ],
    "ci_upper": [
        ci_upper, frequency_ci.high,
        aov_ci.high, cm_ci.high
    ]
})

final_ab["lift_percentage"] = (
    (final_ab["treatment"] - final_ab["control"])
    / final_ab["control"] * 100
)

final_ab["significant"] = final_ab["p_value"] < 0.05
final_ab["srm_p_value"] = srm_p

print("\n--- FINAL A/B SUMMARY ---")
print(final_ab.to_string(index=False))

final_ab.to_csv("data/processed/ab_summary.csv", index=False)

weekly.to_csv("data/processed/ab_weekly_novelty.csv")

print("\nA/B results exported successfully")

# City-wise A/B experiment analysis

city_ab = experiment.groupby(
    ["city", "experiment_group"]
).agg(
    assigned_users=("customer_id", "count"),
    conversion_rate=("converted", "mean"),
    orders_per_user=("night_orders", "mean"),
    cm_per_user=("cm_per_user", "mean")
).reset_index()

city_ab["conversion_rate"] *= 100

print("\n--- CITY-WISE A/B ANALYSIS ---")
print(city_ab.round(4).to_string(index=False))

city_ab.to_csv(
    "data/processed/ab_city_summary.csv",
    index=False
)

# User-segment A/B analysis

experiment["user_segment"] = pd.cut(
    experiment["prior_orders"],
    bins=[-1, 0, 3, np.inf],
    labels=[
        "No Prior Orders",
        "Occasional Users",
        "Frequent Users"
    ]
)

segment_ab = experiment.groupby(
    ["user_segment", "experiment_group"],
    observed=True
).agg(
    assigned_users=("customer_id", "count"),
    conversion_rate=("converted", "mean"),
    orders_per_user=("night_orders", "mean"),
    cm_per_user=("cm_per_user", "mean")
).reset_index()

segment_ab["conversion_rate"] *= 100

print("\n--- USER-SEGMENT A/B ANALYSIS ---")
print(segment_ab.round(4).to_string(index=False))

segment_ab.to_csv(
    "data/processed/ab_segment_summary.csv",
    index=False
)