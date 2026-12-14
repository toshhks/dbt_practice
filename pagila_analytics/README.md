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
