from __future__ import annotations

from datetime import datetime
from pathlib import Path

import yaml
from airflow import DAG
from airflow.providers.airbyte.operators.airbyte import AirbyteTriggerSyncOperator

CONNECTIONS_FILE = Path("/opt/airflow/airbyte/connections.yml")


def _load_connection_ids() -> dict[str, str]:
    data = yaml.safe_load(CONNECTIONS_FILE.read_text(encoding="utf-8"))
    return {
        "pagila": data["pagila"]["connection_id"],
        "sakila": data["sakila"]["connection_id"],
    }


_ids = _load_connection_ids()

with DAG(
    dag_id="replicate_to_snowflake",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["airbyte", "snowflake", "raw"],
) as dag:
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

    [sync_pagila, sync_sakila]
