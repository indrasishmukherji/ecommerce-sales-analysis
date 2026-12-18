-- 02_analysis_queries.sql  |  Business analysis on the NovaMart database (SQLite syntax)
-- Revenue definition: net_sales of orders with order_status = 'Delivered'.
-- Cancelled orders never generated revenue; Returned orders are refunded, so both are excluded.

----------------------------------------------------------------------
-- Q1. Headline KPIs
----------------------------------------------------------------------
SELECT
    ROUND(SUM(oi.net_sales), 0)                              AS revenue,
    ROUND(SUM(oi.profit), 0)                                 AS profit,
    ROUND(100.0 * SUM(oi.profit) / SUM(oi.net_sales), 2)     AS profit_margin_pct,
    COUNT(DISTINCT o.order_id)                               AS orders,
    COUNT(DISTINCT o.customer_id)                            AS active_customers,
    ROUND(SUM(oi.net_sales) / COUNT(DISTINCT o.order_id), 0) AS avg_order_value
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'Delivered';

----------------------------------------------------------------------
-- Q2. Monthly revenue with month-over-month growth (window function LAG)
----------------------------------------------------------------------
WITH monthly AS (
    SELECT o.year_month, ROUND(SUM(oi.net_sales), 0) AS revenue, ROUND(SUM(oi.profit), 0) AS profit
    FROM orders o JOIN order_items oi USING (order_id)
    WHERE o.order_status = 'Delivered'
    GROUP BY o.year_month
)
SELECT year_month, revenue, profit,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY year_month))
             / LAG(revenue) OVER (ORDER BY year_month), 1) AS mom_growth_pct
FROM monthly
ORDER BY year_month;

----------------------------------------------------------------------
-- Q3. Year-over-year growth by quarter
----------------------------------------------------------------------
WITH q AS (
    SELECT o.order_year AS yr, o.quarter, SUM(oi.net_sales) AS revenue
    FROM orders o JOIN order_items oi USING (order_id)
    WHERE o.order_status = 'Delivered'
    GROUP BY o.order_year, o.quarter
)
SELECT a.quarter,
       ROUND(a.revenue, 0) AS rev_2025,
       ROUND(b.revenue, 0) AS rev_2024,
       ROUND(100.0 * (a.revenue - b.revenue) / b.revenue, 1) AS yoy_growth_pct
FROM q a JOIN q b ON a.quarter = b.quarter AND a.yr = 2025 AND b.yr = 2024
ORDER BY a.quarter;

----------------------------------------------------------------------
-- Q4. Category performance: revenue, profit, margin, share of total
----------------------------------------------------------------------
SELECT p.category,
       ROUND(SUM(oi.net_sales), 0)                                   AS revenue,
       ROUND(SUM(oi.profit), 0)                                      AS profit,
       ROUND(100.0 * SUM(oi.profit) / SUM(oi.net_sales), 1)          AS margin_pct,
       ROUND(100.0 * SUM(oi.net_sales) / SUM(SUM(oi.net_sales)) OVER (), 1) AS revenue_share_pct
FROM order_items oi
JOIN orders   o USING (order_id)
JOIN products p USING (product_id)
WHERE o.order_status = 'Delivered'
GROUP BY p.category
ORDER BY revenue DESC;

----------------------------------------------------------------------
-- Q5. Top 3 products in every category (RANK within partition)
----------------------------------------------------------------------
WITH prod_rev AS (
    SELECT p.category, p.product_name, SUM(oi.net_sales) AS revenue, SUM(oi.profit) AS profit
    FROM order_items oi JOIN orders o USING (order_id) JOIN products p USING (product_id)
    WHERE o.order_status = 'Delivered'
    GROUP BY p.category, p.product_name
), ranked AS (
    SELECT *, RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS rnk FROM prod_rev
)
SELECT category, rnk, product_name, ROUND(revenue, 0) AS revenue, ROUND(profit, 0) AS profit
FROM ranked WHERE rnk <= 3
ORDER BY category, rnk;

----------------------------------------------------------------------
-- Q6. Regional & state performance
----------------------------------------------------------------------
SELECT c.region, c.state,
       COUNT(DISTINCT o.order_id)        AS orders,
       ROUND(SUM(oi.net_sales), 0)       AS revenue,
       ROUND(SUM(oi.profit), 0)          AS profit
FROM orders o
JOIN order_items oi USING (order_id)
JOIN customers   c  USING (customer_id)
WHERE o.order_status = 'Delivered'
GROUP BY c.region, c.state
ORDER BY revenue DESC
LIMIT 10;

----------------------------------------------------------------------
-- Q7. Does discounting destroy margin? Profit margin by discount band
----------------------------------------------------------------------
SELECT CASE WHEN oi.discount = 0    THEN '0%'
            WHEN oi.discount <= .10 THEN '1-10%'
            WHEN oi.discount <= .20 THEN '11-20%'
            ELSE '21-30%' END                                   AS discount_band,
       COUNT(*)                                                 AS line_items,
       ROUND(SUM(oi.net_sales), 0)                              AS revenue,
       ROUND(100.0 * SUM(oi.profit) / SUM(oi.net_sales), 1)     AS margin_pct,
       ROUND(100.0 * SUM(CASE WHEN oi.profit < 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_loss_making_items
FROM order_items oi JOIN orders o USING (order_id)
WHERE o.order_status = 'Delivered'
GROUP BY discount_band
ORDER BY MIN(oi.discount);

----------------------------------------------------------------------
-- Q8. Return & cancellation rate by payment method
----------------------------------------------------------------------
SELECT payment_method,
       COUNT(*)                                                              AS orders,
       ROUND(100.0 * SUM(order_status = 'Returned')  / COUNT(*), 1)          AS return_rate_pct,
       ROUND(100.0 * SUM(order_status = 'Cancelled') / COUNT(*), 1)          AS cancel_rate_pct
FROM orders
GROUP BY payment_method
ORDER BY return_rate_pct DESC;

----------------------------------------------------------------------
-- Q9. Delivery performance by ship mode
----------------------------------------------------------------------
SELECT ship_mode, COUNT(*) AS orders, ROUND(AVG(delivery_days), 2) AS avg_days, MAX(delivery_days) AS max_days
FROM orders
GROUP BY ship_mode;

----------------------------------------------------------------------
-- Q10. RFM segmentation (Recency, Frequency, Monetary) using NTILE
----------------------------------------------------------------------
WITH cust AS (
    SELECT o.customer_id,
           CAST(julianday('2025-12-31') - julianday(MAX(o.order_date)) AS INT) AS recency_days,
           COUNT(DISTINCT o.order_id)                                         AS frequency,
           ROUND(SUM(oi.net_sales), 0)                                        AS monetary
    FROM orders o JOIN order_items oi USING (order_id)
    WHERE o.order_status = 'Delivered'
    GROUP BY o.customer_id
), scored AS (
    SELECT *,
           NTILE(4) OVER (ORDER BY recency_days DESC) AS r,   -- 4 = most recent
           NTILE(4) OVER (ORDER BY frequency)         AS f,
           NTILE(4) OVER (ORDER BY monetary)          AS m
    FROM cust
)
SELECT CASE WHEN r = 4 AND f >= 3 AND m >= 3 THEN 'Champions'
            WHEN r >= 3 AND f >= 2               THEN 'Loyal'
            WHEN r = 4                           THEN 'New / Recent'
            WHEN r <= 2 AND f >= 3               THEN 'At Risk'
            WHEN r = 1                           THEN 'Lost'
            ELSE 'Needs Attention' END AS rfm_segment,
       COUNT(*)                         AS customers,
       ROUND(AVG(monetary), 0)          AS avg_spend,
       ROUND(SUM(monetary), 0)          AS total_revenue
FROM scored
GROUP BY rfm_segment
ORDER BY total_revenue DESC;

----------------------------------------------------------------------
-- Q11. Cohort retention: % of each first-purchase-month cohort that buys again in later months
----------------------------------------------------------------------
WITH first_order AS (
    SELECT customer_id, MIN(substr(order_date, 1, 7)) AS cohort_month
    FROM orders WHERE order_status = 'Delivered' GROUP BY customer_id
), activity AS (
    SELECT DISTINCT o.customer_id, f.cohort_month, substr(o.order_date, 1, 7) AS active_month
    FROM orders o JOIN first_order f USING (customer_id)
    WHERE o.order_status = 'Delivered'
), sized AS (
    SELECT cohort_month, COUNT(*) AS cohort_size FROM first_order GROUP BY cohort_month
)
SELECT a.cohort_month, s.cohort_size,
       (CAST(substr(a.active_month,1,4) AS INT) - CAST(substr(a.cohort_month,1,4) AS INT)) * 12
         + CAST(substr(a.active_month,6,2) AS INT) - CAST(substr(a.cohort_month,6,2) AS INT) AS months_since_first,
       COUNT(DISTINCT a.customer_id) AS active_customers,
       ROUND(100.0 * COUNT(DISTINCT a.customer_id) / s.cohort_size, 1) AS retention_pct
FROM activity a JOIN sized s USING (cohort_month)
WHERE a.cohort_month IN ('2024-01', '2024-06')
  AND months_since_first BETWEEN 0 AND 6
GROUP BY a.cohort_month, months_since_first
ORDER BY a.cohort_month, months_since_first;

----------------------------------------------------------------------
-- Q12. Pareto: what share of revenue do the top 20% of customers generate?
----------------------------------------------------------------------
WITH cust AS (
    SELECT o.customer_id, SUM(oi.net_sales) AS revenue
    FROM orders o JOIN order_items oi USING (order_id)
    WHERE o.order_status = 'Delivered' GROUP BY o.customer_id
), ranked AS (
    SELECT revenue, NTILE(5) OVER (ORDER BY revenue DESC) AS quintile FROM cust
)
SELECT quintile,
       COUNT(*)                                                    AS customers,
       ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM cust), 1) AS pct_of_revenue
FROM ranked GROUP BY quintile ORDER BY quintile;

----------------------------------------------------------------------
-- Q13. Running (cumulative) revenue by month for 2025
----------------------------------------------------------------------
SELECT o.year_month,
       ROUND(SUM(oi.net_sales), 0) AS revenue,
       ROUND(SUM(SUM(oi.net_sales)) OVER (ORDER BY o.year_month), 0) AS cumulative_revenue
FROM orders o JOIN order_items oi USING (order_id)
WHERE o.order_status = 'Delivered' AND o.order_year = 2025
GROUP BY o.year_month;

----------------------------------------------------------------------
-- Q14. Products frequently bought together (market-basket pairs)
----------------------------------------------------------------------
SELECT p1.sub_category AS item_a, p2.sub_category AS item_b, COUNT(*) AS times_together
FROM order_items a
JOIN order_items b ON a.order_id = b.order_id AND a.product_id < b.product_id
JOIN products p1 ON p1.product_id = a.product_id
JOIN products p2 ON p2.product_id = b.product_id
WHERE p1.sub_category <> p2.sub_category
GROUP BY item_a, item_b
ORDER BY times_together DESC
LIMIT 10;
