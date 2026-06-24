import pandas as pd

from sqlalchemy import create_engine
from sqlalchemy import text

from src.config.settings import DATABASE_URL


def get_engine():

    return create_engine(
        DATABASE_URL
    )


# ==========================================
# DIM PRODUCT
# ==========================================

def load_dim_product(
    sales_df,
    returns_df
):

    engine = get_engine()

    products = pd.concat(
        [
            sales_df[
                ["stock_code", "description"]
            ],
            returns_df[
                ["stock_code", "description"]
            ]
        ],
        ignore_index=True
    )

    products = (
        products
        .drop_duplicates()
    )

    products = products.rename(
        columns={
            "description": "product_name"
        }
    )

    products["category"] = (
        "Uncategorized"
    )

    products["is_active"] = True

    with engine.begin() as conn:

        for _, row in products.iterrows():

            conn.execute(
                text(
                    """
                    INSERT INTO dim_product
                    (
                        stock_code,
                        product_name,
                        category,
                        is_active
                    )
                    VALUES
                    (
                        :stock_code,
                        :product_name,
                        :category,
                        :is_active
                    )
                    ON CONFLICT
                    (stock_code)
                    DO NOTHING
                    """
                ),
                row.to_dict()
            )


# ==========================================
# DIM CUSTOMER
# ==========================================

def load_dim_customer(
    sales_df,
    returns_df
):

    engine = get_engine()

    customers = pd.concat(
        [
            sales_df[
                ["customer_id"]
            ],
            returns_df[
                ["customer_id"]
            ]
        ],
        ignore_index=True
    )

    customers = (
        customers
        .drop_duplicates()
    )

    customers["customer_type"] = (
        customers["customer_id"]
        .apply(
            lambda x:
            "UNKNOWN"
            if str(x) == "UNKNOWN"
            else "IDENTIFIED"
        )
    )

    with engine.begin() as conn:

        for _, row in customers.iterrows():

            conn.execute(
                text(
                    """
                    INSERT INTO dim_customer
                    (
                        customer_id,
                        customer_type
                    )
                    VALUES
                    (
                        :customer_id,
                        :customer_type
                    )
                    ON CONFLICT
                    (customer_id)
                    DO NOTHING
                    """
                ),
                row.to_dict()
            )


# ==========================================
# DIM DATE
# ==========================================

def load_dim_date(
    sales_df,
    returns_df
):

    engine = get_engine()

    dates = pd.concat(
        [
            sales_df[
                ["transaction_date"]
            ],
            returns_df[
                ["transaction_date"]
            ]
        ],
        ignore_index=True
    )

    dates = (
        dates
        .drop_duplicates()
    )

    dates["date_key"] = (
        pd.to_datetime(
            dates["transaction_date"]
        ).dt.date
    )

    dates["year"] = (
        pd.to_datetime(
            dates["date_key"]
        ).dt.year
    )

    dates["quarter"] = (
        pd.to_datetime(
            dates["date_key"]
        ).dt.quarter
    )

    dates["month"] = (
        pd.to_datetime(
            dates["date_key"]
        ).dt.month
    )

    dates["day"] = (
        pd.to_datetime(
            dates["date_key"]
        ).dt.day
    )

    dates["month_name"] = (
        pd.to_datetime(
            dates["date_key"]
        ).dt.month_name()
    )

    dates["day_of_week"] = (
        pd.to_datetime(
            dates["date_key"]
        ).dt.day_name()
    )

    with engine.begin() as conn:

        for _, row in dates.iterrows():

            conn.execute(
                text(
                    """
                    INSERT INTO dim_date
                    (
                        date_key,
                        year,
                        quarter,
                        month,
                        day,
                        month_name,
                        day_of_week
                    )
                    VALUES
                    (
                        :date_key,
                        :year,
                        :quarter,
                        :month,
                        :day,
                        :month_name,
                        :day_of_week
                    )
                    ON CONFLICT
                    (date_key)
                    DO NOTHING
                    """
                ),
                row.to_dict()
            )


# ==========================================
# LOOKUPS
# ==========================================

def enrich_fact_keys(df):

    engine = get_engine()

    with engine.connect() as conn:
        products = pd.read_sql(
            text("SELECT product_id, stock_code FROM dim_product"),
            conn
        )
        customers = pd.read_sql(
            text("SELECT customer_key, customer_id FROM dim_customer"),
            conn
        )

    df = df.merge(
        products,
        on="stock_code",
        how="left"
    )

    df = df.merge(
        customers,
        on="customer_id",
        how="left"
    )

    df["date_key"] = (
        pd.to_datetime(
            df["transaction_date"]
        ).dt.date
    )

    return df


# ==========================================
# FACT SALES
# ==========================================

def load_fact_sales(
    sales_df
):

    engine = get_engine()

    sales_df = enrich_fact_keys(
        sales_df
    )

    fact_sales = sales_df[
        [
            "date_key",
            "product_id",
            "customer_key",
            "invoice_no",
            "quantity",
            "unit_price",
            "gross_revenue",
            "net_revenue",
            "country",
            "source_system"
        ]
    ]

    with engine.begin() as conn:
        conn.execute(
            text(
                "TRUNCATE TABLE fact_sales RESTART IDENTITY CASCADE"
            )
        )
    
    for chunk in [fact_sales[i:i+5000] for i in range(0, len(fact_sales), 5000)]:
        with engine.begin() as conn:
            chunk.to_sql(
                "fact_sales",
                conn,
                if_exists="append",
                index=False,
                method="multi"
            )


# ==========================================
# FACT RETURNS
# ==========================================

def load_fact_returns(
    returns_df
):

    engine = get_engine()

    returns_df = enrich_fact_keys(
        returns_df
    )

    returns_df["return_amount"] = (
        abs(
            returns_df["quantity"]
        )
        * returns_df["unit_price"]
    )

    fact_returns = returns_df[
        [
            "date_key",
            "product_id",
            "customer_key",
            "invoice_no",
            "quantity",
            "unit_price",
            "return_amount",
            "country",
            "source_system"
        ]
    ]

    with engine.begin() as conn:
        conn.execute(
            text(
                "TRUNCATE TABLE fact_returns RESTART IDENTITY CASCADE"
            )
        )
    for chunk in [fact_returns[i:i+5000] for i in range(0, len(fact_returns), 5000)]:
        with engine.begin() as conn:
            chunk.to_sql(
                "fact_returns",
                conn,
                if_exists="append",
                index=False,
                method="multi"
            )



# ==========================================
# MAIN
# ==========================================

def load_data_warehouse(
    sales_df,
    returns_df
):

    load_dim_product(
        sales_df,
        returns_df
    )

    load_dim_customer(
        sales_df,
        returns_df
    )

    load_dim_date(
        sales_df,
        returns_df
    )

    load_fact_sales(
        sales_df
    )

    load_fact_returns(
        returns_df
    )