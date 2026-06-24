-- ==========================================
-- DIMENSION PRODUCT
-- ==========================================

CREATE TABLE IF NOT EXISTS dim_product (

    product_id SERIAL PRIMARY KEY,

    stock_code VARCHAR(50) UNIQUE NOT NULL,

    product_name VARCHAR(500),

    category VARCHAR(100),

    is_active BOOLEAN DEFAULT TRUE,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);

-- ==========================================
-- DIMENSION CUSTOMER
-- ==========================================

CREATE TABLE IF NOT EXISTS dim_customer (

    customer_key SERIAL PRIMARY KEY,

    customer_id VARCHAR(50) UNIQUE NOT NULL,

    customer_type VARCHAR(20),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);

-- ==========================================
-- DIMENSION DATE
-- ==========================================

CREATE TABLE IF NOT EXISTS dim_date (

    date_key DATE PRIMARY KEY,

    year INTEGER,

    quarter INTEGER,

    month INTEGER,

    day INTEGER,

    month_name VARCHAR(20),

    day_of_week VARCHAR(20)

);