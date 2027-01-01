from db import run_query


def find_sales_drops():
    """Find the months where sales fell by more than 10%."""
    sql = """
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
            ROUND((total_sales - last_month_sales) / last_month_sales * 100, 1) AS change_pct
        FROM compare
        WHERE (total_sales - last_month_sales) / last_month_sales * 100 < -10
        ORDER BY month
    """
    return run_query(sql)


def late_by_month():
    """Find the percentage of late orders for each month."""
    sql = """
        SELECT
    DATE_TRUNC('month', order_purchase_timestamp)::date AS month,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date
             THEN 1 ELSE 0 END) AS late_orders,
    ROUND(100.0 * SUM(CASE WHEN order_delivered_customer_date> order_estimated_delivery_date
             THEN 1 ELSE 0 END) / COUNT(*), 1) AS late_pct
FROM orders
WHERE order_status = 'delivered'
  AND order_purchase_timestamp >= '2017-01-01'
GROUP BY DATE_TRUNC('month', order_purchase_timestamp)::date
ORDER BY month;
    """
    return run_query(sql)

def late_by_state(month):
    """Find the late order percentage and rank for each state in one month."""
    sql = """
        WITH states AS (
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
              AND o.order_purchase_timestamp >= %(month)s::date
              AND o.order_purchase_timestamp <  %(month)s::date + INTERVAL '1 month'
            GROUP BY c.customer_state
            HAVING COUNT(*) >= 100
        )
        SELECT
            RANK() OVER (ORDER BY late_pct DESC) AS late_rank,
            customer_state,
            total_orders,
            late_orders,
            late_pct
        FROM states
        ORDER BY late_rank
    """
    return run_query(sql, {"month": month})

def get_bad_reviews(month, state):
    """Get 20 low-rated customer comments for one month and one state."""
    sql = """
        SELECT
            r.review_score,
            r.review_comment_message
        FROM orders o
        JOIN customers c     ON o.customer_id = c.customer_id
        JOIN order_reviews r ON o.order_id = r.order_id
        WHERE o.order_purchase_timestamp >= %(month)s::date
          AND o.order_purchase_timestamp <  %(month)s::date + INTERVAL '1 month'
          AND c.customer_state = %(state)s
          AND r.review_score <= 2
          AND r.review_comment_message IS NOT NULL
        ORDER BY r.review_id
        LIMIT 20
    """
    return run_query(sql, {"month": month, "state": state})   

def monthly_sales():
    """Get total orders and total sales for each month."""
    sql = """
        SELECT
            DATE_TRUNC('month', o.order_purchase_timestamp)::date AS month,
            COUNT(DISTINCT o.order_id) AS total_orders,
            SUM(oi.price)              AS total_sales
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_status = 'delivered'
          AND o.order_purchase_timestamp >= '2017-01-01'
        GROUP BY DATE_TRUNC('month', o.order_purchase_timestamp)::date
        ORDER BY month
    """
    return run_query(sql)


def daily_sales(month):
    """Get total orders and total sales for each day of one month."""
    sql = """
        SELECT
            o.order_purchase_timestamp::date AS day,
            COUNT(DISTINCT o.order_id) AS total_orders,
            SUM(oi.price)              AS total_sales
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_status = 'delivered'
          AND o.order_purchase_timestamp >= %(month)s::date
          AND o.order_purchase_timestamp <  %(month)s::date + INTERVAL '1 month'
        GROUP BY o.order_purchase_timestamp::date
        ORDER BY total_sales DESC
    """
    return run_query(sql, {"month": month})


if __name__ == "__main__":
    print(monthly_sales())
    print(daily_sales("2017-11-01"))