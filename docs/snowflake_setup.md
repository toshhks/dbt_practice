# Snowflake setup (SADA)

Run these scripts once in Snowsight as `ACCOUNTADMIN` before Airbyte replication.

## Prerequisites

- Snowflake account with `ACCOUNTADMIN`
- Local `.env` with `SNOWFLAKE_USER` and related values (never commit `.env`)

## Steps

1. Open Snowsight → Worksheets.
2. Set role to `ACCOUNTADMIN`.
3. Replace `YOUR_SNOWFLAKE_USER` in `snowflake/01_roles_grants.sql` with your login from `.env` (`SNOWFLAKE_USER`).
4. Run `snowflake/00_warehouse_database.sql` completely.
5. Run `snowflake/01_roles_grants.sql` completely.

## Objects created

| Object | Name |
| --- | --- |
| Warehouse | `SADA_WH` (X-Small, auto-suspend 60s) |
| Database | `SADA` |
| Schemas | `PAGILA_RAW`, `SAKILA_RAW`, `STAGING`, `INTERMEDIATE`, `MARTS`, `ANALYTICS` |
| Roles | `AIRBYTE_LOADER`, `AIRFLOW_DEV`, `DBT_DEV` |

## Smoke checks

```sql
USE ROLE ACCOUNTADMIN;
SHOW WAREHOUSES LIKE 'SADA_WH';
SHOW DATABASES LIKE 'SADA';
SHOW SCHEMAS IN DATABASE SADA;
SHOW ROLES LIKE '%DEV';
SHOW ROLES LIKE 'AIRBYTE_LOADER';

USE ROLE AIRFLOW_DEV;
USE WAREHOUSE SADA_WH;
USE DATABASE SADA;
SELECT CURRENT_ROLE(), CURRENT_WAREHOUSE(), CURRENT_DATABASE();

USE ROLE DBT_DEV;
SELECT CURRENT_ROLE();

USE ROLE AIRBYTE_LOADER;
SELECT CURRENT_ROLE();
```

Expected: each non-admin role can use the warehouse and database. Raw tables appear after Airbyte (next block).

## Notes

- Airflow must never run these DDL scripts.
- Tools must not connect as `ACCOUNTADMIN`.
- Role mapping: Airbyte → `AIRBYTE_LOADER`, Airflow → `AIRFLOW_DEV`, dbt → `DBT_DEV`.
