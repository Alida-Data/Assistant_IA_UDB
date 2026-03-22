from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta
import os

default_args = {
    "owner": "airflow",
    "retries": 1,
    "retry_delay": timedelta(minutes=2), # On réduit à 2min pour tes tests
}

# On définit le chemin racine dans le conteneur
SRC_PATH = "/opt/airflow/src"

with DAG(
    dag_id="udb_etl_pipeline",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule="0 14 * * *", 
    catchup=False,
    tags=["udb", "etl"],
) as dag:

    # Utilisation de export PYTHONPATH pour que les imports entre tes fichiers fonctionnent
    extract_task = BashOperator(
        task_id="extract_udb1",
        bash_command=f"export PYTHONPATH={SRC_PATH} && python {SRC_PATH}/extract/extract_udb1.py" 
    )

    transform_task = BashOperator(
        task_id="transform_udb",
        bash_command=f"export PYTHONPATH={SRC_PATH} && python {SRC_PATH}/transformation/transform_udb.py"
    )

    load_task = BashOperator(
        task_id="load_udb",
        bash_command=f"export PYTHONPATH={SRC_PATH} && python {SRC_PATH}/load/load_udb.py"
    )

    extract_task >> transform_task >> load_task