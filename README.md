# SADA — Snowflake, Airflow, dbt, Airbyte

Practice project that automates Pagila and Sakila setup with Apache Airflow, replicates both databases into Snowflake with Airbyte (separate schemas), and builds Pagila analytics with dbt.

## Stack

| Component | Role |
| --- | --- |
| PostgreSQL | Pagila source database |
| MySQL | Sakila source database |
| Apache Airflow | Source setup, sync triggers, Snowflake checks |
| Airbyte Cloud | Replication from Pagila and Sakila into Snowflake |
| Snowflake | Raw and transformed data warehouse |
| dbt (`pagila_analytics`) | Staging, intermediate, marts, and analytics models |

## Repository layout

```text
.
├── dags/                 # Airflow DAGs
├── docs/                 # Runbooks and GitFlow
├── scripts/              # Shared load helpers
├── snowflake/            # One-time Snowflake DDL and grants
├── airbyte/              # Airbyte Cloud connection IDs
├── pagila_analytics/     # dbt project (later)
├── docker-compose.yaml
├── Dockerfile
└── README.md
```

## Branching

- `master` — stable. No direct commits. Updated only by pull requests from `dev`.
- `dev` — integration branch. All feature work merges here first.
- Feature branches — created from `dev`, named with prefixes such as `feat/`, `fix/`, `chore/`, `test/`, `docs/`, `refactor/`.

All commit messages, README text, comments, and pull request descriptions are written in English. Use Conventional Commits (for example `feat: add pagila setup dag`).

## Secrets

Do not commit secrets.

- Keep a local `.env` for database, Airflow, and Snowflake credentials (gitignored).
- Keep dbt `profiles.yml` outside git (or use a local copy ignored by `.gitignore`).
- Never commit passwords, private keys, or Airbyte tokens.

## Development

Work happens on feature branches cut from `dev`. Open a pull request into `dev`. After the block is accepted, open a release pull request from `dev` into `master`.

### Branch prefixes

| Prefix | Use |
| --- | --- |
| `feat/` | New functionality |
| `fix/` | Bug fix |
| `chore/` | Tooling, repo hygiene, non-product tweaks |
| `test/` | Tests only |
| `docs/` | Documentation only |
| `refactor/` | Internal restructuring without behaviour change |

### Pull requests

1. Create the branch from the latest `dev`.
2. Keep the pull request scoped to one logical block.
3. Review and merge the pull request yourself (or with a peer).
4. The mentor reviews the finished program later; mentor is not required as a collaborator or per-PR reviewer during development.

### Commit messages

Examples:

- `chore: initialize repository`
- `docs: describe development workflow`
- `feat: add pagila and sakila setup dags`
- `feat: add snowflake warehouse database and non-admin roles`
- `feat: add airbyte cloud replication dag`

## Setup

### 1. Source databases (Pagila / Sakila)

See [docs/sources_setup.md](docs/sources_setup.md).

```bash
docker compose up -d --build
```

Trigger Airflow DAGs `setup_pagila` and `setup_sakila` (UI: http://localhost:8080).

### 2. Snowflake roles and schemas

See [docs/snowflake_setup.md](docs/snowflake_setup.md).

Run once in Snowsight as `ACCOUNTADMIN`:

1. `snowflake/00_warehouse_database.sql`
2. `snowflake/01_roles_grants.sql` (replace `YOUR_SNOWFLAKE_USER` first)

Creates warehouse `SADA_WH`, database `SADA`, schemas `PAGILA_RAW` / `SAKILA_RAW` / `STAGING` / `INTERMEDIATE` / `MARTS` / `ANALYTICS`, and roles `AIRBYTE_LOADER`, `AIRFLOW_DEV`, `DBT_DEV`.

### 3. Airbyte Cloud → Snowflake raw

See [docs/airbyte.md](docs/airbyte.md).

1. Put Airbyte application credentials in `.env` (`AIRBYTE_CLIENT_ID`, `AIRBYTE_CLIENT_SECRET`).
2. Connection UUIDs are in `airbyte/connections.yml`.
3. Rebuild Airflow and trigger DAG `replicate_to_snowflake`:

```bash
docker compose up -d --build
```

### 4. Airflow as `AIRFLOW_DEV`

See [docs/airflow_dev_role.md](docs/airflow_dev_role.md).

Airflow Snowflake connection uses `SNOWFLAKE_AIRFLOW_ROLE=AIRFLOW_DEV`. DAG `replicate_to_snowflake` asserts `CURRENT_ROLE()` and checks raw counts. Set `AIRBYTE_SKIP_SYNC=true` (default) while Cloud API Applications are blocked; re-sync in the Airbyte UI if needed, then trigger the DAG.

### 5. dbt (`pagila_analytics`)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp pagila_analytics/profiles.yml.example ~/.dbt/profiles.yml
set -a && source .env && set +a
cd pagila_analytics && dbt debug
```

Snowflake role must be granted once:

```sql
GRANT ROLE DBT_DEV TO USER <your_user>;
```

See [pagila_analytics/README.md](pagila_analytics/README.md). Staging / intermediate / marts / analytics models come next.

## License

Educational / practice repository for the SADA assignment.
