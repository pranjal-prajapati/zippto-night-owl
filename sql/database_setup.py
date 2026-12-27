import pandas as pd
import sqlite3

orders = pd.read_csv("data/processed/orders_clean.csv")
stores = pd.read_csv("data/raw/stores.csv")
rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")

conn = sqlite3.connect("data/processed/zippto.db")

orders.to_sql("orders_clean", conn, if_exists="replace", index=False)
stores.to_sql("stores", conn, if_exists="replace", index=False)
rider_cost.to_sql("rider_cost", conn, if_exists="replace", index=False)

print("Database updated successfully")
print("Orders:", len(orders))
print("Stores:", len(stores))
print("Rider cost rows:", len(rider_cost))
raw_orders = pd.read_csv("data/raw/orders.csv")

raw_orders.to_sql("orders_raw", conn,
                  if_exists="replace", index=False)

print("Raw orders:", len(raw_orders))
experiment = pd.read_csv("data/raw/experiment_assignment.csv")

experiment.to_sql("experiment_assignment", conn,
                  if_exists="replace", index=False)

print("Experiment users:", len(experiment))
conn.close()