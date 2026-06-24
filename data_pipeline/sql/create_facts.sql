-- ==========================================
-- FACT SALES
-- ==========================================

CREATE TABLE IF NOT EXISTS fact_sales (

    sale_id BIGSERIAL PRIMARY KEY,

    date_key DATE NOT NULL,

    product_id INTEGER NOT NULL,

    customer_key INTEGER NOT NULL,

    invoice_no VARCHAR(50),

    quantity NUMERIC(18,2),

    unit_price NUMERIC(18,2),

    gross_revenue NUMERIC(18,2),

    net_revenue NUMERIC(18,2),

    country VARCHAR(100),

    source_system VARCHAR(50),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_sales_product
        FOREIGN KEY (product_id)
        REFERENCES dim_product(product_id),

    CONSTRAINT fk_sales_customer
        FOREIGN KEY (customer_key)
        REFERENCES dim_customer(customer_key),

    CONSTRAINT fk_sales_date
        FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)

);

-- ==========================================
-- FACT RETURNS
-- ==========================================

CREATE TABLE IF NOT EXISTS fact_returns (

    return_id BIGSERIAL PRIMARY KEY,

    date_key DATE NOT NULL,

    product_id INTEGER NOT NULL,

    customer_key INTEGER NOT NULL,

    invoice_no VARCHAR(50),

    quantity NUMERIC(18,2),

    unit_price NUMERIC(18,2),

    return_amount NUMERIC(18,2),

    country VARCHAR(100),

    source_system VARCHAR(50),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_returns_product
        FOREIGN KEY (product_id)
        REFERENCES dim_product(product_id),

    CONSTRAINT fk_returns_customer
        FOREIGN KEY (customer_key)
        REFERENCES dim_customer(customer_key),

    CONSTRAINT fk_returns_date
        FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)

);

-- ==========================================
-- ETL REJECTIONS
-- ==========================================

CREATE TABLE IF NOT EXISTS etl_rejections (

    rejection_id BIGSERIAL PRIMARY KEY,

    source_system VARCHAR(100),

    rejection_reason VARCHAR(255),

    invoice_no VARCHAR(50),

    stock_code VARCHAR(50),

    description TEXT,

    quantity NUMERIC(18,2),

    unit_price NUMERIC(18,2),

    customer_id VARCHAR(50),

    country VARCHAR(100),

    rejected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);