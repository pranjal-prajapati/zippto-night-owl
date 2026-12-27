import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from statsmodels.tsa.statespace.sarimax import SARIMAX

# 1. Load cleaned dataset
orders = pd.read_csv("data/processed/orders_clean.csv")

orders["order_date_ist"] = pd.to_datetime(
    orders["order_date_ist"]
)

# 2. Filter delivered Night Owl orders
night_orders = orders[
    (orders["is_night_owl"] == True) &
    (orders["status"] == "DELIVERED") &
    (orders["order_date_ist"] >= "2026-09-28")
]

# 3. Calculate daily demand
daily_orders = night_orders.groupby("order_date_ist").size()

daily_orders = daily_orders.reindex(
    pd.date_range(
        "2026-09-28",
        orders["order_date_ist"].max()
    ),
    fill_value=0
)

print("\n--- DAILY NIGHT DEMAND ---")
print("Total days:", len(daily_orders))
print("Total night orders:", daily_orders.sum())

# Exclude unusual final day for forecasting only
# Reason for zero orders on 23 November is unconfirmed
forecast_data = daily_orders.loc[:"2026-11-22"]

# 4. Train-test split
train = forecast_data.iloc[:-7]
test = forecast_data.iloc[-7:]

print("\n--- TRAIN TEST SPLIT ---")
print("Training days:", len(train))
print("Testing days:", len(test))

# 5. Train SARIMAX model
model = SARIMAX(
    train,
    order=(1, 0, 1),
    seasonal_order=(1, 0, 0, 7)
)

model_fit = model.fit(disp=False)

print("\n--- MODEL STATUS ---")
print("Model converged:", model_fit.mle_retvals["converged"])

# 6. Predict testing period
predictions = model_fit.forecast(steps=7)
predictions = predictions.clip(lower=0)

comparison = pd.DataFrame({
    "Actual": test,
    "Predicted": predictions.round(2)
})

print("\n--- ACTUAL VS PREDICTED ---")
print(comparison)

# 7. Evaluate model accuracy
rmse = np.sqrt(np.mean((test - predictions) ** 2))

nonzero = test != 0

mape = np.mean(
    abs(
        (test[nonzero] - predictions[nonzero])
        / test[nonzero]
    )
) * 100

print("\n--- MODEL ACCURACY ---")
print("RMSE:", round(rmse, 2))
print("MAPE:", round(mape, 2), "%")

# Compare against a simple weekly baseline
baseline = pd.Series(
    train.iloc[-7:].values,
    index=test.index
)

baseline_rmse = np.sqrt(
    np.mean((test - baseline) ** 2)
)

print("Weekly baseline RMSE:", round(baseline_rmse, 2))

# 8. Retrain model using full forecasting data
final_model = SARIMAX(
    forecast_data,
    order=(1, 0, 1),
    seasonal_order=(1, 0, 0, 7)
)

final_model_fit = final_model.fit(disp=False)

print("\nFinal model converged:",
      final_model_fit.mle_retvals["converged"])

# 9. Forecast next 28 days
future_result = final_model_fit.get_forecast(steps=28)

future_orders = future_result.predicted_mean.clip(lower=0)

confidence = future_result.conf_int(alpha=0.05)

forecast_df = pd.DataFrame({
    "Date": future_orders.index,
    "Predicted_Orders": future_orders.round().astype(int).values,
    "Lower_95": confidence.iloc[:, 0].clip(lower=0).round().values,
    "Upper_95": confidence.iloc[:, 1].clip(lower=0).round().values
})

print("\n--- NEXT 4 WEEKS FORECAST ---")
print(forecast_df.to_string(index=False))

print("\nTotal predicted orders:",
      forecast_df["Predicted_Orders"].sum())

print("Average daily predicted orders:",
      round(forecast_df["Predicted_Orders"].mean(), 2))

# 10. Save forecasting results
forecast_df.to_csv(
    "data/processed/forecast_28_days.csv",
    index=False
)

comparison.to_csv(
    "data/processed/forecast_validation.csv",
    index_label="Date"
)

# 11. Actual vs predicted graph
plt.figure(figsize=(12, 5))

plt.plot(
    test.index, test,
    marker="o",
    color="#0f294a",
    label="Actual Orders"
)

plt.plot(
    predictions.index, predictions,
    marker="o",
    linestyle="--",
    color="#38bdf8",
    label="Predicted Orders"
)

plt.title("Night Owl - Forecast Model Validation")
plt.xlabel("Date")
plt.ylabel("Daily Orders")
plt.legend()
plt.grid(alpha=0.2)
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    "dashboard/screenshots/forecast_validation.png",
    dpi=150
)

plt.close()

# 12. Future demand forecasting graph
plt.figure(figsize=(14, 6))

plt.plot(
    forecast_data.index,
    forecast_data,
    color="#0f294a",
    label="Historical Orders"
)

plt.plot(
    future_orders.index,
    future_orders,
    color="#38bdf8",
    linestyle="--",
    label="28-Day Forecast"
)

plt.fill_between(
    future_orders.index,
    forecast_df["Lower_95"],
    forecast_df["Upper_95"],
    color="#38bdf8",
    alpha=0.2,
    label="95% Prediction Interval"
)

plt.axvline(
    forecast_data.index.max(),
    color="gray",
    linestyle=":"
)

plt.title("Night Owl - 4 Week Demand Forecast")
plt.xlabel("Date")
plt.ylabel("Daily Night Orders")
plt.legend()
plt.grid(alpha=0.2)
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    "dashboard/screenshots/forecast_28_days.png",
    dpi=150
)

plt.close()

print("\nBonus forecasting completed successfully!")