import pandas as pd
from sqlalchemy import create_engine, text
from src.config.settings import DATABASE_URL


def load_rejections(
    rejected_df: pd.DataFrame
):
    """
    Carga registros rechazados
    en la tabla etl_rejections.
    """
    if rejected_df.empty:
        print("No rejected records found.")
        return

    engine = create_engine(
        DATABASE_URL
    )

    columns_to_keep = [
        "source_system",
        "rejection_reason",
        "invoice_no",
        "stock_code",
        "description",
        "quantity",
        "unit_price",
        "customer_id",
        "country"
    ]

    available_columns = [
        c
        for c in columns_to_keep
        if c in rejected_df.columns
    ]

    rejected_df = (
        rejected_df[available_columns]
        .copy()
    )

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE etl_rejections"))

    with engine.begin() as conn:
        rejected_df.to_sql(
            "etl_rejections",
            conn,
            if_exists="append",
            index=False,
            method="multi"
        )

    print(
        f"{len(rejected_df)} rejected rows loaded."
    )