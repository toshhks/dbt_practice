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
    download_pagila,
    extract_pagila,
    load_pagila_task,
    verify_pagila_task,
)

with DAG(
    dag_id="setup_pagila",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["setup", "pagila"],
) as dag:
    download = PythonOperator(
        task_id="download_pagila",
        python_callable=download_pagila,
    )
    extract = PythonOperator(
        task_id="extract_pagila",
        python_callable=extract_pagila,
    )
    load = PythonOperator(
        task_id="load_pagila",
        python_callable=load_pagila_task,
    )
    verify = PythonOperator(
        task_id="verify_pagila_counts",
        python_callable=verify_pagila_task,
    )

    download >> extract >> load >> verify
