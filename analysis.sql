-- SQL analysis of the Olist dataset. Sales are in Brazilian reais (R$), delivered orders only.


/* QUESTION 1: Which states have the highest sales?
   FINDING : SP is first with R$5,067,633 from 40,501 orders.
   NOTE    : COUNT(DISTINCT order_id), because an order with 3 items becomes 3 rows after the join.
*/
SELECT
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.price)              AS total_sales
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN customers c    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY total_sales DESC;


/* QUESTION 2: How much did we sell each month?
   FINDING : November 2017 was the highest month: 7,289 orders and R$987,765.
   NOTE    : DATE_TRUNC turns every date into the 1st of its month.
*/
SELECT
    DATE_TRUNC('month', o.order_purchase_timestamp)::date AS month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.price)              AS total_sales
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY DATE_TRUNC('month', o.order_purchase_timestamp)::date
ORDER BY month;


/* QUESTION 3: Which months had more than 6,500 orders?
   FINDING : 6 months: November 2017 and January to May 2018.
   NOTE    : A CTE gives a query a name, so its result can be used like a table.
*/
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', o.order_purchase_timestamp)::date AS month,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(oi.price)              AS total_sales
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY DATE_TRUNC('month', o.order_purchase_timestamp)::date
)
SELECT month, total_orders
FROM monthly
WHERE total_orders > 6500
ORDER BY month;


/* QUESTION 4: In which months did sales fall by more than 10%?
   FINDING : June 2017 (-13.8%), December 2017 (-26.5%), February 2018 (-10.6%), June 2018 (-12.4%).
   NOTE    : LAG brings in the previous month. 2016 is skipped because it has too few orders.
*/
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', o.order_purchase_timestamp)::date AS month,
        SUM(oi.price) AS total_sales
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY DATE_TRUNC('month', o.order_purchase_timestamp)::date
),
compare AS (
    SELECT
        month,
        total_sales,
        LAG(total_sales) OVER (ORDER BY month) AS last_month_sales
    FROM monthly
    WHERE month >= '2017-01-01'
)
SELECT
    month,
    total_sales,
    last_month_sales,
    total_sales - last_month_sales AS change,
    ROUND((total_sales - last_month_sales) / last_month_sales * 100, 1) AS change_pct
FROM compare
WHERE (total_sales - last_month_sales) / last_month_sales * 100 < -10
ORDER BY month;


/* QUESTION 5: Which states lost the most sales in December 2017?
   FINDING : SP lost the most money (-R$75,838). MG fell more for its size (-31.3% against -21.6%).
   NOTE    : CASE WHEN puts November and December side by side.
*/
WITH state_sales AS (
    SELECT
        c.customer_state,
        SUM(CASE WHEN o.order_purchase_timestamp >= '2017-11-01'
                  AND o.order_purchase_timestamp <  '2017-12-01'
                 THEN oi.price ELSE 0 END) AS nov_sales,
        SUM(CASE WHEN o.order_purchase_timestamp >= '2017-12-01'
                  AND o.order_purchase_timestamp <  '2018-01-01'
                 THEN oi.price ELSE 0 END) AS dec_sales
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN customers c    ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_state
)
SELECT
    customer_state,
    nov_sales,
    dec_sales,
    dec_sales - nov_sales AS change,
    ROUND((dec_sales - nov_sales) / nov_sales * 100, 1) AS change_pct
FROM state_sales
ORDER BY change;


/* QUESTION 6: Was November 2017 a normal month?
   FINDING : No. 24 November had 1,147 orders, and that date matches Black Friday.
             December fell 26.5% from November but was 12% higher than October.
   NOTE    : Using < '2017-12-01' includes all of 30 November.
*/
SELECT
    o.order_purchase_timestamp::date AS day,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.price)              AS total_sales
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
  AND o.order_purchase_timestamp >= '2017-11-01'
  AND o.order_purchase_timestamp <  '2017-12-01'
GROUP BY o.order_purchase_timestamp::date
ORDER BY total_sales DESC;


/* QUESTION 7: What percentage of orders were delivered late each month?
   FINDING : March 2018 was the worst month, with 21.4% late.
   NOTE    : 100.0 keeps the decimals. Late means delivered after the promised date.
*/
SELECT
    DATE_TRUNC('month', order_purchase_timestamp)::date AS month,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date
             THEN 1 ELSE 0 END) AS late_orders,
    ROUND(100.0 * SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date
             THEN 1 ELSE 0 END) / COUNT(*), 1) AS late_pct
FROM orders
WHERE order_status = 'delivered'
  AND order_purchase_timestamp >= '2017-01-01'
GROUP BY DATE_TRUNC('month', order_purchase_timestamp)::date
ORDER BY month;


/* QUESTION 8: Do late orders get lower ratings?
   FINDING : Yes. Late orders average 2.55 stars, on-time orders 4.28.
   NOTE    : This shows a link, not proof of the cause.
*/
SELECT
    CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
         THEN 'Late' ELSE 'On time' END AS delivery_status,
    COUNT(*) AS total_reviews,
    ROUND(AVG(r.review_score), 2) AS avg_rating
FROM orders o
JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY 1;


/* QUESTION 9: Which states had the most late deliveries in March 2018?
   FINDING : ES had the highest rate (44.4%) but only 133 orders.
             RJ was next (36.9%) with 319 late orders.
   NOTE    : WHERE filters rows before grouping. HAVING filters groups after counting.
*/
SELECT
    c.customer_state,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
             THEN 1 ELSE 0 END) AS late_orders,
    ROUND(100.0 * SUM(CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
             THEN 1 ELSE 0 END) / COUNT(*), 1) AS late_pct
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
  AND o.order_purchase_timestamp >= '2018-03-01'
  AND o.order_purchase_timestamp <  '2018-04-01'
GROUP BY c.customer_state
HAVING COUNT(*) >= 100
ORDER BY late_pct DESC;
