import pandas as pd
import numpy as np

# Load raw datasets
orders = pd.read_csv("data/raw/orders.csv")
customers = pd.read_csv("data/raw/customers.csv")

print("Datasets loaded successfully")

def inspect_df(df, name):
    print(f"\n=== {name} ===")

    print("Shape:", df.shape)

    print("\nData Types & Non-Null Counts:")
    df.info()

    print("\nMissing Values (%):")
    print((df.isna().mean() * 100).round(2))

    print("\nExact Duplicate Rows:")
    print(df.duplicated().sum())

    print("\nSummary Stats:")
    print(df.describe(include="all").T)


inspect_df(orders, "ORDERS")
inspect_df(customers, "CUSTOMERS")

# Load remaining CSV datasets
stores = pd.read_csv("data/raw/stores.csv")
riders = pd.read_csv("data/raw/riders.csv")
experiment = pd.read_csv("data/raw/experiment_assignment.csv")
rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")

# Inspect remaining datasets
inspect_df(stores, "STORES")
inspect_df(riders, "RIDERS")
inspect_df(experiment, "EXPERIMENT ASSIGNMENT")
inspect_df(rider_cost, "RIDER COST BY HOUR")

# Primary Key and Cardinality Check

print("\n=== PRIMARY KEY CHECK ===")

print("Total order rows:", len(orders))
print("Unique Order IDs:", orders["order_id"].nunique())

print("Total customer rows:", len(customers))
print("Unique Customer IDs:", customers["customer_id"].nunique())

print("Total store rows:", len(stores))
print("Unique Store IDs:", stores["store_id"].nunique())

print("Total rider rows:", len(riders))
print("Unique Rider IDs:", riders["rider_id"].nunique())

print("Total experiment rows:", len(experiment))
print("Unique Experiment Customer IDs:", experiment["customer_id"].nunique())

print("Total rider cost rows:", len(rider_cost))
print("Unique Hours:", rider_cost["hour"].nunique())

# Foreign Key Check

print("\n=== FOREIGN KEY CHECK ===")

print("Unmatched Customers:",
      (~orders["customer_id"].isin(customers["customer_id"])).sum())

print("Unmatched Stores:",
      (~orders["store_id"].isin(stores["store_id"])).sum())

print("Unmatched Riders:",
      (~orders["rider_id"].isin(riders["rider_id"])).sum())

print("Unmatched Experiment Customers:",
      (~experiment["customer_id"].isin(customers["customer_id"])).sum())

print("Customers Without Experiment Assignment:",
      (~customers["customer_id"].isin(experiment["customer_id"])).sum())

# DATA CLEANING PIPELINE

# 1. Remove exact duplicate orders

print("\n=== EXACT DUPLICATE CLEANING ===")

before = len(orders)

orders = orders.drop_duplicates()

after = len(orders)

print("Rows before cleaning:", before)
print("Rows removed:", before - after)
print("Rows after cleaning:", after)
print("Remaining exact duplicates:", orders.duplicated().sum())

# Duplicate Order ID Check

print("\n=== DUPLICATE ORDER ID CHECK ===")

print("Repeated Order IDs:", orders["order_id"].duplicated().sum())

duplicate_orders = orders[
    orders["order_id"].duplicated(keep=False)
]

print(duplicate_orders.sort_values("order_id").head(10).to_string(index=False))

# Check conflicting duplicate records

check_columns = [
    "customer_id", "store_id", "rider_id",
    "status", "gmv", "discount", "delivery_fee",
    "promo_code", "promised_minutes",
    "delivered_minutes", "is_test"
]

conflicts = duplicate_orders.groupby("order_id")[check_columns].nunique(dropna=False)

print("\n=== DUPLICATE CONFLICT CHECK ===")
print((conflicts > 1).sum())

# City Names Inspection

print("\n=== CITY NAMES BEFORE CLEANING ===")

print(orders["city"].value_counts())

# Standardize City names

city_map = {
    'blr': 'Bengaluru',
    'bangalore': 'Bengaluru',
    'bengaluru': 'Bengaluru',
    'bombay': 'Mumbai',
    'mumbai': 'Mumbai',
    'gurgaon': 'Gurugram',
    'gurugram': 'Gurugram',
    'hyd': 'Hyderabad',
    'hyderabad': 'Hyderabad'
}

orders['city_clean'] = (
    orders['city'].astype(str).str.strip().str.lower().map(city_map)
    .fillna(orders['city'].astype(str).str.strip().str.title())
)

print("\n=== CITY STANDARDIZATION ===")

print(orders["city_clean"].value_counts())

print("Unique cities:", orders["city_clean"].nunique())

print("Rows affected:", (orders["city"] != orders["city_clean"]).sum())

# Timestamp Format Check

print("\n=== TIMESTAMP FORMAT CHECK ===")

utc_mask = orders["created_at"].str.endswith("Z")

print("UTC timestamp rows:", utc_mask.sum())

print("Non-Z timestamp rows:", (~utc_mask).sum())

print("\nUTC Timestamp Samples:")
print(orders.loc[utc_mask, "created_at"].head())

print("\nNon-Z Timestamp Samples:")
print(orders.loc[~utc_mask, "created_at"].head())

# Convert UTC timestamps to IST

orders['order_ts_ist'] = pd.to_datetime(
    orders['created_at'].where(utc_mask), utc=True
).dt.tz_convert('Asia/Kolkata')

orders.loc[~utc_mask, 'order_ts_ist'] = pd.to_datetime(
    orders.loc[~utc_mask, 'created_at']
).dt.tz_localize('Asia/Kolkata')

orders['order_hour_ist'] = orders['order_ts_ist'].dt.hour
orders['order_date_ist'] = orders['order_ts_ist'].dt.date

print("Invalid timestamps:", orders['order_ts_ist'].isna().sum())
print("Orders Start:", orders['order_ts_ist'].min())
print("Orders End:", orders['order_ts_ist'].max())

# Verify duplicate order details

check = orders.groupby('order_id')[
    ['city_clean', 'order_ts_ist']
].nunique()

print("\n=== DUPLICATE FINAL CHECK ===")
print((check > 1).sum())

# Remove duplicate order IDs

before = len(orders)

orders = orders.drop_duplicates(subset=['order_id'], keep='last')

print("\n=== DUPLICATE ORDER ID CLEANING ===")
print("Rows removed:", before - len(orders))
print("Remaining rows:", len(orders))
print("Remaining duplicate IDs:", orders['order_id'].duplicated().sum())

# Flag Night Owl orders

orders['is_night_owl'] = orders['order_hour_ist'].isin([0, 1, 2, 3])

print("\n=== NIGHT OWL FLAG ===")
print(orders['is_night_owl'].value_counts())  

# Exclude internal test orders

before = len(orders)

orders = orders[~orders['is_test']]

print("\n=== TEST ORDER CLEANING ===")
print("Test rows removed:", before - len(orders))
print("Remaining rows:", len(orders))
print("Remaining test rows:", orders['is_test'].sum()) 

# Refund Inspection

print("\n=== REFUND INSPECTION ===")

print(orders['status'].value_counts())

print("Negative GMV rows:", (orders['gmv'] < 0).sum())

# Flag refund records

orders['is_refund'] = orders['status'] == 'REFUNDED'

print("\n=== REFUND FLAG ===")
print(orders['is_refund'].value_counts())

# Missing values check

print("\n=== MISSING VALUES CHECK ===")
print(orders.isna().sum())

# Handle missing values

orders['promo_code'] = orders['promo_code'].fillna('No Promo')

print("\n=== MISSING VALUES HANDLING ===")

print("Missing promo codes:", orders['promo_code'].isna().sum())

print(orders[orders['delivered_minutes'].isna()]['status'].value_counts())

# Final data quality validation

print("\n=== FINAL DATA QUALITY VALIDATION ===")

print("Final rows:", len(orders))
print("Exact duplicates:", orders.duplicated().sum())
print("Duplicate order IDs:", orders['order_id'].duplicated().sum())
print("Test orders:", orders['is_test'].sum())
print("Unique cities:", orders['city_clean'].nunique())
print("Invalid timestamps:", orders['order_ts_ist'].isna().sum())
print("Unmatched customers:", (~orders['customer_id'].isin(customers['customer_id'])).sum())  

# Cleaning Summary Table

cleaning_summary = pd.DataFrame({
    'Cleaning Step': [
        'Raw Data',
        'Exact Duplicates Removed',
        'Duplicate Order IDs Removed',
        'Test Orders Removed',
        'Final Cleaned Data'
    ],
    'Row Count': [340249, 1133, 2569, 900, len(orders)]
})

print("\n=== CLEANING SUMMARY ===")
print(cleaning_summary.to_string(index=False))

# Export cleaned dataset

orders.to_csv('data/processed/orders_clean.csv', index=False)

print("\nCleaned dataset exported successfully")

# Raw UTC timestamp count

raw_orders = pd.read_csv("data/raw/orders.csv")

print("\n=== RAW UTC COUNT ===")
print("Raw UTC rows:", raw_orders['created_at'].str.endswith('Z').sum())