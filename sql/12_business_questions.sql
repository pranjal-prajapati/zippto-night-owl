-- Q1: Total delivered orders after cleaning

SELECT COUNT(*) AS total_delivered_orders
FROM orders_clean
WHERE status = 'DELIVERED';

-- Q2: Net GMV by city since launch

SELECT d.city_clean,
       ROUND(SUM(d.gmv + COALESCE(r.gmv, 0)), 2) AS net_gmv
FROM orders_clean d
LEFT JOIN orders_clean r
    ON r.order_id = d.order_id || '-R'
    AND r.status = 'REFUNDED'
WHERE d.status = 'DELIVERED'
AND d.order_date_ist >= '2026-09-28'
GROUP BY d.city_clean
ORDER BY net_gmv DESC;

-- Q3: Night orders share since launch

SELECT COUNT(*) AS total_orders,
       SUM(is_night_owl) AS night_orders,
       ROUND(SUM(is_night_owl) * 100.0 / COUNT(*), 2) AS night_share
FROM orders_clean
WHERE status = 'DELIVERED'
AND order_date_ist >= '2026-09-28';

-- Q4: Average order value for night and day

SELECT CASE
           WHEN is_night_owl = 1 THEN 'Night'
           ELSE 'Day'
       END AS hour_band,
       ROUND(AVG(gmv), 2) AS AOV
FROM orders_clean
WHERE status = 'DELIVERED'
AND order_date_ist >= '2026-09-28'
GROUP BY hour_band;

-- Q5: On-time delivery percentage

SELECT CASE
           WHEN is_night_owl = 1 THEN 'Night'
           ELSE 'Day'
       END AS hour_band,
       ROUND(AVG(CASE
           WHEN delivered_minutes <= promised_minutes THEN 1
           ELSE 0
       END) * 100, 2) AS on_time_percentage
FROM orders_clean
WHERE status = 'DELIVERED'
AND order_date_ist >= '2026-09-28'
GROUP BY hour_band;

-- Q6: Night store fixed cost calculation

SELECT
    (SELECT COUNT(*) FROM stores
     WHERE night_enabled = 1) AS night_stores,

    CAST(JULIANDAY(MAX(order_date_ist)) -
    JULIANDAY('2026-09-28') AS INTEGER) + 1
    AS calendar_nights

FROM orders_clean;

-- Q6: Contribution margin per order

SELECT CASE
           WHEN o.is_night_owl = 1 THEN 'Night'
           ELSE 'Day'
       END AS hour_band,

       COUNT(*) AS total_orders,

       ROUND(SUM((o.gmv - o.discount) * 0.22
           + o.delivery_fee), 2) AS net_revenue,

       SUM(r.rider_cost_per_order) AS rider_cost,

       COUNT(*) * 7 AS packaging_cost

FROM orders_clean o
JOIN rider_cost r
    ON o.order_hour_ist = r.hour
WHERE o.status = 'DELIVERED'
AND o.order_date_ist >= '2026-09-28'
GROUP BY hour_band;

-- Q6: Contribution margin per order

SELECT CASE
           WHEN o.is_night_owl = 1 THEN 'Night'
           ELSE 'Day'
       END AS hour_band,

       ROUND(
           (SUM((o.gmv - o.discount) * 0.22
           + o.delivery_fee
           - r.rider_cost_per_order - 7)
           - CASE
               WHEN o.is_night_owl = 1 THEN
    (SELECT COUNT(*) FROM stores
     WHERE night_enabled = 1)
    *
    (SELECT CAST(JULIANDAY(MAX(order_date_ist)) -
     JULIANDAY('2026-09-28') AS INTEGER) + 1
     FROM orders_clean)
    * 2300
               ELSE 0
             END) / COUNT(*), 2
       ) AS cm_per_order

FROM orders_clean o
JOIN rider_cost r
    ON o.order_hour_ist = r.hour
WHERE o.status = 'DELIVERED'
AND o.order_date_ist >= '2026-09-28'
GROUP BY hour_band;

-- Q7: City-wise night contribution margin

SELECT o.city_clean,

       COUNT(*) AS total_orders,

       ROUND(
           (SUM((o.gmv - o.discount) * 0.22
           + o.delivery_fee
           - r.rider_cost_per_order - 7)
           - (SELECT COUNT(*) FROM stores s
              WHERE s.city = o.city_clean
              AND s.night_enabled = 1)
*
(SELECT CAST(JULIANDAY(MAX(order_date_ist)) -
 JULIANDAY('2026-09-28') AS INTEGER) + 1
 FROM orders_clean)
* 2300)
           / COUNT(*), 2
       ) AS cm_per_order

FROM orders_clean o
JOIN rider_cost r
    ON o.order_hour_ist = r.hour
WHERE o.status = 'DELIVERED'
AND o.order_date_ist >= '2026-09-28'
AND o.is_night_owl = 1
GROUP BY o.city_clean
ORDER BY cm_per_order ASC;

-- Q8: Night repeat rate

WITH customer_orders AS (
    SELECT customer_id,
           COUNT(*) AS night_orders
    FROM orders_clean
    WHERE status = 'DELIVERED'
    AND is_night_owl = 1
    AND order_date_ist >= '2026-09-28'
    GROUP BY customer_id
)

SELECT COUNT(*) AS total_night_customers,
       SUM(CASE WHEN night_orders >= 2
           THEN 1 ELSE 0 END) AS repeat_customers,
       ROUND(AVG(CASE WHEN night_orders >= 2
           THEN 1 ELSE 0 END) * 100, 2) AS repeat_rate
FROM customer_orders;

-- Q9: Refund rate for night and day

SELECT CASE
           WHEN d.is_night_owl = 1 THEN 'Night'
           ELSE 'Day'
       END AS hour_band,

       ROUND(SUM(d.gmv), 2) AS gross_gmv,

       ROUND(ABS(SUM(COALESCE(r.gmv, 0))), 2)
           AS refunded_gmv,

       ROUND(ABS(SUM(COALESCE(r.gmv, 0)))
           * 100.0 / SUM(d.gmv), 2) AS refund_rate

FROM orders_clean d
LEFT JOIN orders_clean r
    ON r.order_id = d.order_id || '-R'
    AND r.status = 'REFUNDED'
WHERE d.status = 'DELIVERED'
AND d.order_date_ist >= '2026-09-28'
GROUP BY hour_band;

-- Q10: Duplicate order rows removed

SELECT COUNT(*) AS raw_rows,
       COUNT(DISTINCT order_id) AS unique_orders,
       COUNT(*) - COUNT(DISTINCT order_id)
           AS duplicates_removed
FROM orders_raw;

-- Q11: Raw rows with UTC timestamps

SELECT COUNT(*) AS utc_rows
FROM orders_raw
WHERE created_at LIKE '%Z';

-- Q12: Free delivery vs control group

SELECT e.experiment_group,
       COUNT(DISTINCT e.customer_id) AS assigned_users,
       COUNT(o.order_id) AS night_orders,

       ROUND(COUNT(o.order_id) * 1.0 /
       COUNT(DISTINCT e.customer_id), 4)
       AS orders_per_user

FROM experiment_assignment e
LEFT JOIN orders_clean o
    ON e.customer_id = o.customer_id
    AND o.status = 'DELIVERED'
    AND o.is_night_owl = 1
    AND o.order_date_ist >= '2026-09-28'

GROUP BY e.experiment_group;
-- Q12: Percentage lift

WITH experiment_results AS (
    SELECT e.experiment_group,
           COUNT(o.order_id) * 1.0 /
           COUNT(DISTINCT e.customer_id) AS orders_per_user
    FROM experiment_assignment e
    LEFT JOIN orders_clean o
        ON e.customer_id = o.customer_id
        AND o.status = 'DELIVERED'
        AND o.is_night_owl = 1
        AND o.order_date_ist >= '2026-09-28'
    GROUP BY e.experiment_group
)

SELECT ROUND(
    (t.orders_per_user - c.orders_per_user)
    / c.orders_per_user * 100, 2
) AS lift_percentage
FROM experiment_results t
CROSS JOIN experiment_results c
WHERE t.experiment_group = 'free_delivery'
AND c.experiment_group = 'control';