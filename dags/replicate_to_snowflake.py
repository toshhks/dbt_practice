from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

import yaml
from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import BranchPythonOperator, PythonOperator
from airflow.providers.airbyte.operators.airbyte import AirbyteTriggerSyncOperator
from airflow.utils.trigger_rule import TriggerRule

import sys

SCRIPTS_DIR = Path("/opt/airflow/scripts")
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.append(str(SCRIPTS_DIR))

from snowflake_checks import (  # noqa: E402
    assert_airflow_dev_role,
    verify_raw_counts,
)

CONNECTIONS_FILE = Path("/opt/airflow/airbyte/connections.yml")


def _load_connection_ids() -> dict[str, str]:
    data = yaml.safe_load(CONNECTIONS_FILE.read_text(encoding="utf-8"))
    return {
        "pagila": data["pagila"]["connection_id"],
        "sakila": data["sakila"]["connection_id"],
    }


def _airbyte_sync_enabled() -> bool:
    # Default skip while Airbyte Cloud trial returns 403 on Applications.
    flag = os.environ.get("AIRBYTE_SKIP_SYNC", "true").strip().lower()
    return flag not in {"1", "true", "yes", "y"}


def choose_sync_path() -> str:
    if _airbyte_sync_enabled():
        return "sync_pagila_to_snowflake"
    return "skip_airbyte_sync"


_ids = _load_connection_ids()

with DAG(
    dag_id="replicate_to_snowflake",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["airbyte", "snowflake", "raw", "airflow_dev"],
) as dag:
    assert_role = PythonOperator(
        task_id="assert_airflow_dev_role",
        python_callable=assert_airflow_dev_role,
    )

    branch = BranchPythonOperator(
        task_id="choose_airbyte_sync",
        python_callable=choose_sync_path,
    )

    sync_pagila = AirbyteTriggerSyncOperator(
        task_id="sync_pagila_to_snowflake",
        airbyte_conn_id="airbyte_default",
        connection_id=_ids["pagila"],
        asynchronous=False,
        timeout=3600,
        wait_seconds=30,
    )

    sync_sakila = AirbyteTriggerSyncOperator(
        task_id="sync_sakila_to_snowflake",
        airbyte_conn_id="airbyte_default",
        connection_id=_ids["sakila"],
        asynchronous=False,
        timeout=3600,
        wait_seconds=30,
    )

    skip_sync = EmptyOperator(task_id="skip_airbyte_sync")

    join = EmptyOperator(
        task_id="after_sync",
        trigger_rule=TriggerRule.NONE_FAILED_MIN_ONE_SUCCESS,
    )

    verify = PythonOperator(
        task_id="verify_raw_counts",
        python_callable=verify_raw_counts,
    )

    assert_role >> branch
    branch >> sync_pagila >> sync_sakila >> join
    branch >> skip_sync >> join
    join >> verify
