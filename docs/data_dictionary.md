# Data Dictionary – Zippto Night Owl

## 1. Dataset Overview

The dataset contains transactional, customer, store, rider, experimental and operational cost information used to evaluate the performance and profitability of Night Owl.

## 2. Source Tables

| Table | Expected Primary Key | Raw Rows | Date Range / Coverage |
|---|---|---:|---|
| orders.csv | order_id | 340,249 | August–November 2026 |
| customers.csv | customer_id | 42,000 | June 2025–August 2026 signups |
| stores.csv | store_id | 28 | Four cities |
| riders.csv | rider_id | 240 | Four cities |
| experiment_assignment.csv | customer_id | 42,000 | 28 September 2026 assignment |
| cost_rider_by_hour.csv | Hour | 24 | Hours 0–23 |
| cost_sheet.json | Not applicable | Not applicable | Operational cost parameters |

## 3. Important Order Fields

| Column | Description |
|---|---|
| order_id | Order or refund record identifier |
| customer_id | Customer identifier |
| store_id | Store identifier |
| rider_id | Delivery rider identifier |
| city | Original city name |
| created_at | Original transaction timestamp |
| source_system | Source of transaction |
| status | Delivered, cancelled or refunded |
| gmv | Gross merchandise value in INR |
| discount | Discount amount in INR |
| delivery_fee | Delivery charge in INR |
| promo_code | Promotional code |
| promised_minutes | Promised delivery duration |
| delivered_minutes | Actual delivery duration |
| is_test | Test transaction indicator |

## 4. Derived Fields

| Column | Description |
|---|---|
| city_clean | Standardized city name |
| order_ts_ist | Timestamp converted to IST |
| order_hour_ist | Hour extracted from IST timestamp |
| order_date_ist | Transaction date in IST |
| is_night_owl | Indicates transactions between 00:00 and 04:00 IST, excluding 04:00 |
| is_refund | Indicates refund records |

## 5. Data Quality Observations

- Duplicate transaction records and repeated order identifiers.
- Inconsistent city names and spelling variations.
- Mixed UTC and IST timestamps.
- Refunds represented as negative GMV records.
- Test transactions requiring exclusion.
- Missing promotional codes and delivery durations.
- Customer identifiers requiring referential integrity checks.

## 6. Business Definitions

- **Valid delivered order:** A non-test, deduplicated transaction with DELIVERED status.
- **Night Owl:** Orders placed from 00:00 to before 04:00 IST.
- **Launch date:** 28 September 2026.
- **Gross margin on goods:** 22%.
- **Packaging cost:** INR 7 per delivered order.
- **Night store cost:** INR 2,300 per enabled store per calendar night.
- **Experiment groups:** Control and Free Delivery.

## 7. Cleaned Dataset Summary

| Metric | Value |
|---|---:|
| Raw order records | 340,249 |
| Final cleaned records | 335,647 |
| Delivered records | 316,981 |
| Refund records | 10,005 |
| Cancelled records | 8,661 |
| Remaining duplicate order IDs | 0 |
| Standardized cities | 4 |
| Night-enabled stores | 16 |

Raw source files are retained separately from processed datasets to ensure reproducibility.