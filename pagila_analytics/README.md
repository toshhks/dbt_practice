# pagila_analytics

dbt project for Pagila analytics on Snowflake (`SADA`), role `DBT_DEV`.

## Setup

```bash
# from repo root
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

mkdir -p ~/.dbt
cp pagila_analytics/profiles.yml.example ~/.dbt/profiles.yml
# ensure SNOWFLAKE_* env vars are exported (or use direnv / source .env)

cd pagila_analytics
dbt debug
dbt source freshness
```

Layers: `STAGING` / `INTERMEDIATE` (views), `MARTS` (tables), `ANALYTICS` (views).

- Staging is source-only 1:1 cleaning; upper layers use `{{ ref() }}` only.
- PK tests + relationships in `schema.yml`; singular tests under `tests/`.
- Docs: `dbt docs generate && dbt docs serve`.
- CI: `.github/workflows/dbt.yml` runs `dbt parse` / `dbt test` (needs Snowflake repo secrets).
