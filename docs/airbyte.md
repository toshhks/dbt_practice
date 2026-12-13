# Airbyte → Snowflake (raw)

Local `abctl` / Kind was skipped: not enough RAM on the laptop. Replication uses **Airbyte Cloud**.

## Architecture

| Piece | Choice |
| --- | --- |
| Orchestrator | Airbyte Cloud |
| Pagila source | Neon Postgres (public), loaded from local Docker Pagila |
| Sakila source | TiDB Cloud Starter (MySQL protocol), loaded from local Docker Sakila |
| Destination | Snowflake `SADA`, role `AIRBYTE_LOADER`, warehouse `SADA_WH` |
| Schemas | `PAGILA_RAW`, `SAKILA_RAW` |
| Sync mode | Replicate source / full refresh style; schedule **Manual** (Airflow triggers) |

Local Postgres/MySQL stay for Airflow `setup_pagila` / `setup_sakila`. Cloud copies exist so Airbyte Cloud can reach the sources without a TCP tunnel.

## UI checklist (already done)

1. Sources: `pagila_postgres` (Neon), `sakila_mysql` (TiDB).
2. Destination: `snowflake_sada` (`AIRBYTE_LOADER`, `SADA_WH`, `SADA`).
3. Connections:
   - Pagila → namespace `PAGILA_RAW` (no views, no `payment_p*`).
   - Sakila → namespace `SAKILA_RAW` (base tables).
4. First syncs succeeded; IDs live in `airbyte/connections.yml`.

## API access for Airflow

1. Airbyte Cloud → profile / email → **User settings → Applications**.
2. Create an application named `sada-airflow` (or reuse an existing / default app if create fails).
3. Copy **Client ID** and **Client Secret** into local `.env`:

```bash
AIRBYTE_CLIENT_ID=...
AIRBYTE_CLIENT_SECRET=...
```

4. Airflow connection `airbyte_default` is injected from compose (see `docker-compose.yaml`):
   - Host: `https://api.airbyte.com/v1/`
   - Login / Password: Client ID / Client Secret
   - Schema (token URL): `v1/applications/token`

If **Create an application** returns a generic UI error, refresh, try another browser, or check whether a default application already exists and use its credentials.

## Trigger from Airflow

DAG `replicate_to_snowflake` runs both Cloud connections via `AirbyteTriggerSyncOperator`.

```bash
docker compose up -d --build
# unpause + trigger replicate_to_snowflake in the Airflow UI (http://localhost:8080)
```

Connection UUIDs:

| Source | Schema | UUID |
| --- | --- | --- |
| Pagila | `PAGILA_RAW` | `6a4cef8b-7cbd-4c46-9014-bc57148c9531` |
| Sakila | `SAKILA_RAW` | `26080e7c-d1ae-4bbb-a125-feefd362cc1b` |

## Expected raw counts (Spot-check in Snowsight)

```sql
USE ROLE AIRBYTE_LOADER;
USE WAREHOUSE SADA_WH;
USE DATABASE SADA;

SELECT COUNT(*) FROM PAGILA_RAW.FILM;      -- 1000
SELECT COUNT(*) FROM PAGILA_RAW.PAYMENT;   -- 16049
SELECT COUNT(*) FROM SAKILA_RAW.FILM;      -- 1000
SELECT COUNT(*) FROM SAKILA_RAW.PAYMENT;   -- 16044
```
