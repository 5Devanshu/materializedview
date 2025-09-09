-- Drop if already exists
DROP MATERIALIZED VIEW IF EXISTS mv_sales_summary;

-- ========================
-- Materialized View
-- ========================

CREATE MATERIALIZED VIEW mv_sales_summary AS
SELECT
    t.year,
    t.month,
    c.country,
    COUNT(f.invoice_no) AS total_orders,
    SUM(f.quantity * f.unit_price) AS total_sales
FROM fact_sales f
JOIN dim_customer c ON f.customer_id = c.customer_id
JOIN dim_time t ON f.time_id = t.time_id
GROUP BY t.year, t.month, c.country;

-- ========================
-- Index for faster lookups
-- ========================

CREATE INDEX idx_mv_sales_summary
ON mv_sales_summary(year, month, country);
