# Airflow as `AIRFLOW_DEV`

Block 5: Airflow talks to Snowflake only with the non-admin role `AIRFLOW_DEV`, asserts `CURRENT_ROLE()`, then verifies raw row counts. Replication can be re-triggered via Airbyte when API credentials exist.

## What changed

| Piece | Behaviour |
| --- | --- |
| Airflow connection | `snowflake_default` with `role=AIRFLOW_DEV` (from `.env`) |
| DAG `replicate_to_snowflake` | `assert_airflow_dev_role` → optional Airbyte sync → `verify_raw_counts` |
| Counts | `scripts/expected_counts.json` vs `PAGILA_RAW` / `SAKILA_RAW` |

There is no `ACCOUNTADMIN` (or other admin role) in the Airflow Snowflake connection.

## `.env`

Already present from earlier blocks:

```bash
SNOWFLAKE_ACCOUNT=...
SNOWFLAKE_USER=...
SNOWFLAKE_PASSWORD=...
SNOWFLAKE_WAREHOUSE=SADA_WH
SNOWFLAKE_DATABASE=SADA
SNOWFLAKE_AIRFLOW_ROLE=AIRFLOW_DEV
```

Optional:

```bash
# true (default): skip Airbyte API sync (needed while Cloud Applications return 403)
# false: trigger both connections via AirbyteTriggerSyncOperator
AIRBYTE_SKIP_SYNC=true
```

## One-time Snowflake grant

If Airflow fails with `Role 'AIRFLOW_DEV' ... is not granted to this user`, run once in Snowsight as `ACCOUNTADMIN` (replace the username):

```sql
USE ROLE ACCOUNTADMIN;
GRANT ROLE AIRFLOW_DEV TO USER TOSHHKS;
```

(`01_roles_grants.sql` still has the `YOUR_SNOWFLAKE_USER` placeholder — grant the real user explicitly.)

## Run

1. Confirm raw data already exists (or click **Sync now** in Airbyte Cloud for both connections).
2. Rebuild Airflow so the Snowflake provider is installed:

```bash
docker compose up -d --build
```

3. In Airflow UI (`http://localhost:8080`), unpause and trigger `replicate_to_snowflake`.

Expected task path with skip enabled:

```text
assert_airflow_dev_role
  → choose_airbyte_sync
  → skip_airbyte_sync
  → after_sync
  → verify_raw_counts
```

`assert_airflow_dev_role` fails if `CURRENT_ROLE()` is not `AIRFLOW_DEV`.  
`verify_raw_counts` fails if film/payment/… counts diverge from `expected_counts.json`.

## When Airbyte API works

1. Put `AIRBYTE_CLIENT_ID` / `AIRBYTE_CLIENT_SECRET` in `.env`.
2. Set `AIRBYTE_SKIP_SYNC=false`.
3. Rebuild/restart compose and run the same DAG — sync tasks run before the count check.
