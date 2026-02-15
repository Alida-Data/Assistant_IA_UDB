from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    "owner": "airflow",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="udb_etl_pipeline",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule_interval="0 6 * * *",  #  Tous les jours à 06h00
    catchup=False,
    tags=["udb", "etl"],
) as dag:

    extract_task = BashOperator(
        task_id="extract_udb",
        bash_command="python /opt/airflow/src/extraction/extract.py"
    )

    transform_task = BashOperator(
        task_id="transform_udb",
        bash_command="python /opt/airflow/src/transformation/transform_udb.py"
    )

    load_task = BashOperator(
        task_id="load_udb",
        bash_command="python /opt/airflow/src/load/load_udb.py"
    )

    extract_task >> transform_task >> load_task
