# DataMart ETL Sales Pipeline

A production-ready ETL pipeline built with Apache Airflow that ingests, cleans, and loads retail transaction data from two heterogeneous sources into a PostgreSQL analytical data warehouse.

---

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Technologies](#technologies)
- [Data Sources](#data-sources)
- [Data Model](#data-model)
- [Business Rules](#business-rules)
- [Pipeline Stages](#pipeline-stages)
- [Setup and Installation](#setup-and-installation)
- [Environment Variables](#environment-variables)
- [Airflow Configuration](#airflow-configuration)
- [Business Questions](#business-questions)
- [Design Decisions](#design-decisions)

---

## Overview

DataMart is an online retail company that needed a unified analytical repository combining two years of historical transaction data with an ongoing daily feed. This project delivers a fully orchestrated ETL pipeline that extracts raw data, applies business rules, separates sales from returns, and loads structured dimensional tables ready for analysis.

---

## Problem Statement

DataMart operates with two separate transaction datasets stored in different formats and schemas:

- A CSV file (`data.csv`) with current transactional data
- An Excel file (`online_retail_II.xlsx`) with two years of historical records

Both datasets represent the same type of business events but differ in column names, date formats, and product code conventions. The pipeline must unify both sources, resolve ambiguities, enforce business rules, and produce a clean analytical model that answers key business questions around revenue, returns, customer behavior, and product performance.

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Apache Airflow                        │
│                  (Orchestration Layer)                   │
│                                                         │
│  ┌──────────┐   ┌──────────┐   ┌──────────────────┐    │
│  │ Extract  │──▶│Transform │──▶│      Load        │    │
│  │ Source 1 │   │ & Clean  │   │  PostgreSQL DWH  │    │
│  │ Source 2 │   │ Validate │   │  (Remote Server) │    │
│  └──────────┘   └──────────┘   └──────────────────┘    │
└─────────────────────────────────────────────────────────┘

Raw Data → Clean → Validate → Business Rules → Warehouse
  CSV         Pandas    Reject log   Sales/Returns   Star Schema
  Excel                              Split
```

---

## Project Structure

```
data_pipeline/
├── dags/
│   └── etl_sales_pipeline.py       # Airflow DAG definition
├── data/
│   ├── raw/
│   │   ├── data.csv                # Source 1: current transactions
│   │   └── online_retail_II.xlsx   # Source 2: historical transactions
│   └── clean/                      # Reserved for future use
├── sql/
│   ├── create_dimensions.sql       # DDL for dimension tables
│   └── create_facts.sql            # DDL for fact tables
├── src/
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py             # Centralized configuration and env vars
│   ├── extract/
│   │   ├── __init__.py
│   │   ├── sales_source_1.py       # CSV extractor
│   │   └── sales_source_2.py       # Excel extractor
│   ├── transform/
│   │   ├── __init__.py
│   │   ├── cleaner.py              # Column standardization, date parsing
│   │   ├── validator.py            # Business rule validation, rejection log
│   │   └── business_rules.py       # Sales/returns split, revenue calculation
│   ├── load/
│   │   ├── __init__.py
│   │   ├── rejection_loader.py     # Loads rejected records to etl_rejections
│   │   └── warehouse_loader.py     # Loads dimensions and facts to PostgreSQL
│   └── utils/
│       ├── __init__.py
│       └── helpers.py
├── logs/                           # Airflow task execution logs
├── plugins/                        # Airflow custom plugins (reserved)
├── docker-compose.yml              # Full Airflow stack definition
├── requirements.txt                # Python dependencies
└── README.md
```

---

## Technologies

| Technology | Version | Purpose |
|---|---|---|
| Apache Airflow | 2.10.0 | Pipeline orchestration and scheduling |
| PostgreSQL | 15 | Airflow metadata database |
| PostgreSQL | Remote | Analytical data warehouse |
| Python | 3.12 | Core pipeline language |
| pandas | 2.1.4 | Data manipulation and transformation |
| SQLAlchemy | 2.x | Database connectivity layer |
| psycopg2-binary | 2.9.10 | PostgreSQL driver |
| openpyxl | 3.1.5 | Excel file reading |
| pyarrow | 17.0.0 | Columnar data support |
| python-dotenv | 1.0.1 | Environment variable management |
| Docker | latest | Container runtime |
| Docker Compose | latest | Multi-container orchestration |

---

## Data Sources

### Source 1 — `data.csv`

- **Format:** CSV (ISO-8859-1 encoding)
- **Rows:** ~541,909
- **Columns:** `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`
- **Origin:** [Kaggle Online Retail Dataset](https://www.kaggle.com/datasets/thedevastator/online-retail-transaction-dataset)

### Source 2 — `online_retail_II.xlsx`

- **Format:** Excel (.xlsx)
- **Rows:** ~525,461
- **Columns:** `Invoice`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `Price`, `Customer ID`, `Country`
- **Note:** Column names differ from Source 1. `Price` maps to `unit_price`, `Invoice` maps to `invoice_no`, `Customer ID` (with space) maps to `customer_id`.

### Schema Unification

Both sources are normalized to a common schema after extraction:

| Unified Column | Source 1 | Source 2 |
|---|---|---|
| `invoice_no` | `InvoiceNo` | `Invoice` |
| `stock_code` | `StockCode` | `StockCode` |
| `description` | `Description` | `Description` |
| `quantity` | `Quantity` | `Quantity` |
| `invoice_date` | `InvoiceDate` | `InvoiceDate` |
| `unit_price` | `UnitPrice` | `Price` |
| `customer_id` | `CustomerID` | `Customer ID` |
| `country` | `Country` | `Country` |

---

## Data Model

The warehouse follows a **star schema** design with two fact tables and three dimension tables.

```
                    ┌─────────────┐
                    │  dim_date   │
                    │─────────────│
                    │ date_key PK │
                    │ year        │
                    │ quarter     │
                    │ month       │
                    │ month_name  │
                    │ day         │
                    │ day_of_week │
                    └──────┬──────┘
                           │
┌──────────────┐    ┌──────┴───────┐    ┌───────────────┐
│ dim_product  │    │  fact_sales  │    │ dim_customer  │
│──────────────│    │──────────────│    │───────────────│
│ product_id PK│◀───│ product_id   │───▶│ customer_key  │
│ stock_code   │    │ customer_key │    │ customer_id   │
│ product_name │    │ date_key     │    │ customer_type │
│ category     │    │ invoice_no   │    └───────────────┘
│ is_active    │    │ quantity     │
└──────────────┘    │ unit_price   │
                    │ gross_revenue│
                    │ net_revenue  │
                    │ country      │
                    │ source_system│
                    └──────────────┘

                    ┌──────────────────┐
                    │  fact_returns    │
                    │──────────────────│
                    │ return_id PK     │
                    │ date_key         │
                    │ product_id       │
                    │ customer_key     │
                    │ invoice_no       │
                    │ quantity         │
                    │ unit_price       │
                    │ return_amount    │
                    │ country          │
                    │ source_system    │
                    └──────────────────┘

                    ┌──────────────────┐
                    │  etl_rejections  │
                    │──────────────────│
                    │ source_system    │
                    │ rejection_reason │
                    │ invoice_no       │
                    │ stock_code       │
                    │ description      │
                    │ quantity         │
                    │ unit_price       │
                    │ customer_id      │
                    │ country          │
                    └──────────────────┘
```

---

## Business Rules

### Enforced Rules

| Rule | Implementation |
|---|---|
| `quantity <= 0` is a return, not a sale | Records split into `fact_sales` and `fact_returns` |
| `unit_price <= 0` is invalid for a sale | Record rejected and logged to `etl_rejections` |
| All dates standardized to UTC | `tz_localize("UTC")` applied during cleaning |
| Product codes normalized to uppercase, no spaces | Applied in `cleaner.py` |
| Gross revenue = `quantity × unit_price` | Calculated before load |
| Net revenue = gross revenue minus returns for same product and day | Calculated via daily aggregation join |

### Ambiguity Decisions

**Transactions without Customer ID**
Included in the analysis. Replaced with `"UNKNOWN"` and tagged as `customer_type = UNKNOWN` in `dim_customer`. This allows comparison between identified and anonymous customers.

**Product description variations**
Canonical name chosen using `.str.title()` normalization (e.g., `CANDLE HOLDER WHITE` → `Candle Holder White`). Applied consistently across all records.

**Duplicate records across sources**
Deduplicated using a composite key of `invoice_no`, `stock_code`, `invoice_date`, `quantity`, `customer_id`. Source 1 takes priority over Source 2 when duplicates exist.

**Product categories**
Assigned as `"Uncategorized"` for all products since no external catalog API was implemented. Category enrichment is a documented extension point.

---

## Pipeline Stages

The DAG `etl_sales_pipeline` runs on a daily schedule with 2 automatic retries.

```
extract_source_1 ──┐
                   ├──▶ clean ──▶ validate ──▶ business_rules ──▶ load_rejections ──▶ load_warehouse
extract_source_2 ──┘
```

| Stage | Description |
|---|---|
| **Extract** | Reads CSV and Excel files, normalizes column names, tags source system |
| **Clean** | Standardizes product codes, descriptions, customer IDs, and dates to UTC |
| **Validate** | Rejects records with invalid price, missing date, missing stock code |
| **Business Rules** | Splits sales and returns, calculates gross and net revenue, deduplicates |
| **Load Rejections** | Writes rejected records to `etl_rejections` with rejection reason |
| **Load Warehouse** | Loads dimensions (upsert) and facts (truncate + reload) in chunks of 5,000 rows |

### Idempotency

- `fact_sales` and `fact_returns` are **truncated** before each load. Running the pipeline twice produces the same result.
- `dim_product`, `dim_customer`, `dim_date` use `ON CONFLICT DO NOTHING` to avoid duplicates.
- `etl_rejections` is **truncated** before each load.

---

## Setup and Installation

### Prerequisites

- Docker and Docker Compose installed
- Raw data files placed in `data/raw/`
- `.env` file configured (see below)

### Steps

```bash
# 1. Clone the repository
git clone <https://github.com/andguz8a/data_pipeline.git>
cd data_pipeline

# 2. Create the .env file
cp .env.example .env
# Edit .env with your database credentials

# 3. Fix log directory permissions
sudo chown -R 50000:0 logs
sudo chmod -R 775 logs

# 4. Start the stack
docker compose up -d

# 5. Wait for airflow-init to complete (~30 seconds)
docker logs airflow_init

# 6. Access the Airflow UI
# http://localhost:8080
# Username: admin | Password: admin

# 7. Enable and trigger the DAG
# Search for: etl_sales_pipeline
# Toggle ON, then click "Trigger DAG"
```

---

## Environment Variables

| Variable | Description |
|---|---|
| `AIRFLOW_DB_USER` | Airflow metadata database user |
| `AIRFLOW_DB_PASSWORD` | Airflow metadata database password |
| `AIRFLOW_DB_NAME` | Airflow metadata database name |
| `DB_HOST` | Warehouse PostgreSQL host |
| `DB_PORT` | Warehouse PostgreSQL port |
| `DB_NAME` | Warehouse database name |
| `DB_USER` | Warehouse database user |
| `DB_PASSWORD` | Warehouse database password |
| `RAW_PATH` | Path to raw data files inside container |
| `CLEAN_PATH` | Path to clean data output inside container |
| `ENVIRONMENT` | Deployment environment (`dev` / `prod`) |

---

## Airflow Configuration

| Setting | Value |
|---|---|
| Executor | LocalExecutor |
| Schedule | `@daily` |
| Retries | 2 |
| Catchup | False |
| Start date | 2026-06-23 |

---

## Business Questions

### 1. Monthly evolution of net sales

```sql
SELECT
    d.year,
    d.month,
    d.month_name,
    SUM(fs.net_revenue) AS net_sales
FROM fact_sales fs
JOIN dim_date d ON fs.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;
```

### 2. Categories by gross revenue and return proportion

```sql
SELECT
    p.category,
    SUM(fs.gross_revenue) AS gross_revenue,
    COALESCE(SUM(fr.return_amount), 0) AS total_returns,
    ROUND(
        COALESCE(SUM(fr.return_amount), 0) /
        NULLIF(SUM(fs.gross_revenue), 0) * 100, 2
    ) AS return_rate_pct
FROM fact_sales fs
JOIN dim_product p ON fs.product_id = p.product_id
LEFT JOIN fact_returns fr ON fr.product_id = p.product_id
GROUP BY p.category
ORDER BY gross_revenue DESC;
```

### 3. Top 10 products by net revenue and return rate

```sql
-- Top 10 by net revenue
SELECT
    p.stock_code,
    p.product_name,
    SUM(fs.net_revenue) AS net_revenue
FROM fact_sales fs
JOIN dim_product p ON fs.product_id = p.product_id
GROUP BY p.stock_code, p.product_name
ORDER BY net_revenue DESC
LIMIT 10;

-- Top 10 by return rate
SELECT
    p.stock_code,
    p.product_name,
    SUM(fs.quantity) AS units_sold,
    ABS(SUM(fr.quantity)) AS units_returned,
    ROUND(
        ABS(SUM(fr.quantity)) /
        NULLIF(SUM(fs.quantity), 0) * 100, 2
    ) AS return_rate_pct
FROM fact_sales fs
JOIN dim_product p ON fs.product_id = p.product_id
LEFT JOIN fact_returns fr ON fr.product_id = p.product_id
GROUP BY p.stock_code, p.product_name
HAVING SUM(fs.quantity) > 0
ORDER BY return_rate_pct DESC
LIMIT 10;
```

### 4. Countries by transaction volume and average ticket

```sql
SELECT
    country,
    COUNT(DISTINCT invoice_no) AS total_transactions,
    ROUND(AVG(gross_revenue), 2) AS avg_ticket
FROM fact_sales
GROUP BY country
ORDER BY total_transactions DESC;
```

### 5. Identified vs anonymous customer behavior

```sql
SELECT
    c.customer_type,
    COUNT(DISTINCT fs.invoice_no) AS total_transactions,
    ROUND(AVG(fs.gross_revenue), 2) AS avg_ticket,
    SUM(fs.gross_revenue) AS total_revenue
FROM fact_sales fs
JOIN dim_customer c ON fs.customer_key = c.customer_key
GROUP BY c.customer_type
ORDER BY total_revenue DESC;
```

### 6. Products with inconsistent descriptions and total unique codes

```sql
-- Products with multiple names for the same code
SELECT
    stock_code,
    COUNT(DISTINCT product_name) AS name_variations,
    STRING_AGG(DISTINCT product_name, ' | ') AS names
FROM dim_product
GROUP BY stock_code
HAVING COUNT(DISTINCT product_name) > 1
ORDER BY name_variations DESC;

-- Total unique product codes
SELECT COUNT(DISTINCT stock_code) AS total_unique_codes
FROM dim_product;
```

### 7. Business recommendation

> To be completed after running the queries above against the loaded data. The recommendation must be backed by specific numbers from the analysis — for example, identifying product categories with disproportionately high return rates, countries with high transaction volume but low average ticket, or anonymous customers representing a significant share of revenue that warrants a customer identification strategy.

---

## Design Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Source priority on duplicates | Source 1 over Source 2 | Source 1 is the current feed; Source 2 is historical backfill |
| Transactions without customer ID | Included as `UNKNOWN` | Preserves revenue data; allows anonymous vs identified analysis |
| Canonical product name | `.str.title()` normalization | Consistent, deterministic, no manual mapping required |
| Category assignment | `"Uncategorized"` for all | No catalog API implemented; documented as extension point |
| Fact table reload strategy | Truncate + reload in 5,000-row chunks | Ensures idempotency; avoids connection timeouts on large loads |
| Date timezone | UTC | Standardized per business requirement ||