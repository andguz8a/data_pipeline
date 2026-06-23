from airflow import DAG
from airflow.operators.python import PythonOperator

from datetime import datetime

from src.extract.api_extractor import extract_users
from src.transform.transformer import transform_users
from src.load.postgres_loader import load_users

with DAG(
    dag_id="etl_api_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False
) as dag:

    extract_task = PythonOperator(
        task_id="extract_users",
        python_callable=extract_users
    )

    transform_task = PythonOperator(
        task_id="transform_users",
        python_callable=transform_users
    )

    load_task = PythonOperator(
        task_id="load_users",
        python_callable=load_users
    )

    extract_task >> transform_task >> load_task