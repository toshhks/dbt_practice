# dbt setup (`pagila_analytics`)

Matches LMS Part 6 §4.1 and sources/freshness from §4.3.

## Install

```bash
cd <repo>
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Pinned: `dbt-core==1.12.8`, `dbt-snowflake==1.12.6`.

## Profile

```bash
cp pagila_analytics/profiles.yml.example ~/.dbt/profiles.yml
set -a && source .env && set +a
```

Uses `SNOWFLAKE_DBT_ROLE` (`DBT_DEV`). Do not commit `~/.dbt/profiles.yml`.

## Snowflake grant

```sql
USE ROLE ACCOUNTADMIN;
GRANT ROLE DBT_DEV TO USER TOSHHKS;
```

## Accept

```bash
cd pagila_analytics
dbt debug
dbt source freshness   # defined; static dump may warn/error on age — OK for definition
```

## Layout (best practices §6)

| Path | Role |
| --- | --- |
| `models/staging/sources.yml` | Raw Pagila + freshness (`_AIRBYTE_EXTRACTED_AT`); DB via `SNOWFLAKE_DATABASE` |
| `models/staging/` | 1:1 clean/rename/cast — only `source()`, never `ref()` to other models |
| `models/intermediate/` | Joins/bridges before marts — only `ref()` |
| `models/marts/` | `dim_` / `fact_` business entities — only `ref()` |
| `models/analytics/` | Stage 1 report views — only `ref()` |
| `tests/` | Singular business-rule SQL tests |
| `macros/` | `generate_schema_name`, `rental_hours` |
| `.github/workflows/dbt.yml` | CI: `dbt parse` + `dbt test` on PR/push (Snowflake repo secrets) |

Column descriptions live in each layer’s `schema.yml` (`dbt docs generate`).
