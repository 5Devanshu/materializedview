-- Drop existing tables (for fresh runs)
DROP TABLE IF EXISTS fact_sales CASCADE;
DROP TABLE IF EXISTS dim_customer CASCADE;
DROP TABLE IF EXISTS dim_time CASCADE;
DROP TABLE IF EXISTS dim_product CASCADE;

-- ========================
-- Dimension Tables
-- ========================

CREATE TABLE dim_customer (
    customer_id SERIAL PRIMARY KEY,
    customer_name TEXT,
    country TEXT
);

CREATE TABLE dim_time (
    time_id SERIAL PRIMARY KEY,
    year INT,
    month INT,
    day INT
);

CREATE TABLE dim_product (
    product_id SERIAL PRIMARY KEY,
    description TEXT,
    unit_price NUMERIC(10,2)
);

-- ========================
-- Fact Table
-- ========================

CREATE TABLE fact_sales (
    sales_id SERIAL PRIMARY KEY,
    invoice_no TEXT,
    customer_id INT REFERENCES dim_customer(customer_id),
    time_id INT REFERENCES dim_time(time_id),
    product_id INT REFERENCES dim_product(product_id),
    quantity INT,
    unit_price NUMERIC(10,2)
);
