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

## Layout

| Path | Role |
| --- | --- |
| `models/staging/sources.yml` | Raw Pagila tables + freshness on `_AIRBYTE_EXTRACTED_AT` |
| `models/staging/` | Clean/rename/cast (models next) |
| `models/intermediate/` | Bridges / enriched (next) |
| `models/marts/` | Dims / facts (next) |
| `models/analytics/` | Stage 1 queries (next) |
| `macros/generate_schema_name.sql` | Custom schema = layer name (`STAGING`, not `ANALYTICS_STAGING`) |
