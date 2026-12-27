# Data Cleaning Log – Zippto Night Owl

## 1. Cleaning Summary

| Cleaning Step | Affected Rows | Remaining Rows |
|---|---:|---:|
| Initial raw dataset | — | 340,249 |
| Exact duplicate removal | 1,133 | 339,116 |
| Repeated order ID removal | 2,569 | 336,547 |
| Test transaction removal | 900 | 335,647 |
| Final cleaned dataset | — | 335,647 |

Total records removed: 4,602.

## 2. Data Quality Issues and Resolutions

| Issue | Affected Records | Resolution |
|---|---:|---|
| Exact duplicates | 1,133 | Removed identical records |
| Repeated order IDs | 2,569 | Checked consistency and retained one record per ID |
| City naming variations | 102,281 | Standardized city names |
| UTC timestamps in raw data | 102,224 | Converted UTC timestamps to IST |
| Test transactions | 900 | Excluded from analysis |
| Missing promotional codes | 277,075 | Replaced with No Promo |
| Missing delivery durations | 18,666 | Retained as missing for cancelled and refunded records |
| Negative GMV refund records | 10,005 | Retained and linked to original orders for financial analysis |

Affected-record counts are measured at the relevant cleaning or inspection stage and are not additive.

## 3. Timestamp Standardization

UTC timestamps were converted to Asia/Kolkata time, while existing IST timestamps were localized appropriately. Order date and hour were derived after timezone standardization to prevent incorrect daypart classification.

Night Owl orders were identified using the 00:00–04:00 IST window, excluding 04:00.

## 4. Final Validation

| Validation Check | Result |
|---|---:|
| Final cleaned records | 335,647 |
| Remaining exact duplicates | 0 |
| Remaining repeated order IDs | 0 |
| Remaining test transactions | 0 |
| Invalid timestamps | 0 |
| Unmatched customer identifiers | 0 |
| Standardized cities | 4 |
| Delivered records | 316,981 |
| Refunded records | 10,005 |
| Cancelled records | 8,661 |

## 5. Reproducibility

All cleaning operations were implemented programmatically using Python and Pandas. Original source files were preserved without manual modification.

Cleaning script: `notebooks/01_inspection_cleaning.py`

Processed output: `data/processed/orders_clean.csv`