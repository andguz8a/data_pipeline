from datetime import datetime

import pandas as pd

from airflow import DAG
from airflow.operators.python import PythonOperator

from src.extract.sales_source_1 import (
    extract_sales_source_1
)

from src.extract.sales_source_2 import (
    extract_sales_source_2
)

from src.transform.cleaner import (
    clean_dataframe
)

from src.transform.validator import (
    validate_dataframe
)

from src.transform.business_rules import (
    apply_business_rules
)

from src.load.rejection_loader import (
    load_rejections
)

from src.load.warehouse_loader import (
    load_data_warehouse
)


def run_etl():

    print(
        "Starting extraction..."
    )

    source_1 = (
        extract_sales_source_1()
    )

    source_2 = (
        extract_sales_source_2()
    )

    print(
        f"Source 1 rows: {len(source_1)}"
    )

    print(
        f"Source 2 rows: {len(source_2)}"
    )

    df = pd.concat(
        [
            source_1,
            source_2
        ],
        ignore_index=True
    )

    print(
        f"Combined rows: {len(df)}"
    )

    print(
        "Cleaning..."
    )

    df = clean_dataframe(df)

    print(
        "Validating..."
    )

    valid_df, rejected_df = (
        validate_dataframe(df)
    )

    print(
        f"Valid rows: {len(valid_df)}"
    )

    print(
        f"Rejected rows: {len(rejected_df)}"
    )

    print(
        "Applying business rules..."
    )

    sales_df, returns_df = (
        apply_business_rules(
            valid_df
        )
    )

    print(
        f"Sales rows: {len(sales_df)}"
    )

    print(
        f"Returns rows: {len(returns_df)}"
    )

    print(
        "Loading rejections..."
    )

    load_rejections(
        rejected_df
    )

    print(
        "Loading warehouse..."
    )

    load_data_warehouse(
        sales_df,
        returns_df
    )

    print(
        "ETL completed successfully."
    )


default_args = {
    "owner": "anderson",
    "depends_on_past": False,
    "retries": 2
}

with DAG(

    dag_id="etl_sales_pipeline",

    description=
    "Retail Sales ETL Pipeline",

    default_args=default_args,

    start_date=datetime(
        2026,
        6,
        23
    ),

    schedule="@daily",

    catchup=False,

    tags=[
        "etl",
        "retail",
        "postgres"
    ]

) as dag:

    etl_task = PythonOperator(

        task_id="run_full_etl",

        python_callable=run_etl

    )

    etl_task