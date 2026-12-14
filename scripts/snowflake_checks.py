from __future__ import annotations

import json
import os
from pathlib import Path

from airflow.providers.snowflake.hooks.snowflake import SnowflakeHook

EXPECTED_COUNTS_PATH = Path("/opt/airflow/scripts/expected_counts.json")
SNOWFLAKE_CONN_ID = "snowflake_default"


def _hook() -> SnowflakeHook:
    return SnowflakeHook(snowflake_conn_id=SNOWFLAKE_CONN_ID)


def assert_airflow_dev_role() -> None:
    """Fail unless the Airflow Snowflake session uses AIRFLOW_DEV (never ACCOUNTADMIN)."""
    expected = os.environ.get("SNOWFLAKE_AIRFLOW_ROLE", "AIRFLOW_DEV").upper()
    role = _hook().get_first("SELECT CURRENT_ROLE()")[0]
    if str(role).upper() != expected:
        raise AssertionError(
            f"Snowflake session role must be {expected}, got {role!r}. "
            "Check AIRFLOW_CONN_SNOWFLAKE_DEFAULT / SNOWFLAKE_AIRFLOW_ROLE."
        )
    print(f"CURRENT_ROLE() OK: {role}")


def _load_expected() -> dict:
    return json.loads(EXPECTED_COUNTS_PATH.read_text(encoding="utf-8"))


def _count(schema: str, table: str) -> int:
    sql = f'SELECT COUNT(*) FROM "{schema}"."{table.upper()}"'
    return int(_hook().get_first(sql)[0])


def verify_raw_counts() -> None:
    """Compare Snowflake raw table counts to scripts/expected_counts.json."""
    expected = _load_expected()
    checks = [
        ("PAGILA_RAW", "pagila"),
        ("SAKILA_RAW", "sakila"),
    ]
    mismatches: list[str] = []

    for schema, source_key in checks:
        for table, want in expected[source_key].items():
            got = _count(schema, table)
            line = f"{schema}.{table.upper()}: got={got} expected={want}"
            print(line)
            if got != want:
                mismatches.append(line)

    if mismatches:
        raise AssertionError("Raw count mismatches:\n" + "\n".join(mismatches))
    print("All raw counts match expected_counts.json")
