from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

from airflow import DAG
from airflow.operators.python import PythonOperator

SCRIPTS_DIR = Path("/opt/airflow/scripts")
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.append(str(SCRIPTS_DIR))

from load_sources import (  # noqa: E402
    download_sakila,
    extract_sakila,
    load_sakila_task,
    verify_sakila_task,
)

with DAG(
    dag_id="setup_sakila",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["setup", "sakila"],
) as dag:
    download = PythonOperator(
        task_id="download_sakila",
        python_callable=download_sakila,
    )
    extract = PythonOperator(
        task_id="extract_sakila",
        python_callable=extract_sakila,
    )
    load = PythonOperator(
        task_id="load_sakila",
        python_callable=load_sakila_task,
    )
    verify = PythonOperator(
        task_id="verify_sakila_counts",
        python_callable=verify_sakila_task,
    )

    download >> extract >> load >> verify
