# SADA — Snowflake, Airflow, dbt, Airbyte

Practice project that automates Pagila and Sakila setup with Apache Airflow, replicates both databases into Snowflake with Airbyte (separate schemas), and builds Pagila analytics with dbt.

## Stack

| Component | Role |
| --- | --- |
| PostgreSQL | Pagila source database |
| MySQL | Sakila source database |
| Apache Airflow | Source setup, sync triggers, Snowflake checks |
| Airbyte (`abctl`) | Replication from Pagila and Sakila into Snowflake |
| Snowflake | Raw and transformed data warehouse |
| dbt (`pagila_analytics`) | Staging, intermediate, marts, and analytics models |

## Repository layout (planned)

```text
.
├── dags/                 # Airflow DAGs
├── docs/                 # Runbooks and GitFlow
├── pagila_analytics/     # dbt project
├── scripts/              # Shared load helpers
├── snowflake/            # One-time Snowflake DDL and grants
├── docker-compose.yaml
├── .env.example
└── README.md
```

## Branching

- `master` — stable. No direct commits. Updated only by pull requests from `dev`.
- `dev` — integration branch. All feature work merges here first.
- Feature branches — created from `dev`, named with prefixes such as `feat/`, `fix/`, `chore/`, `test/`, `docs/`, `refactor/`.

All commit messages, README text, comments, and pull request descriptions are written in English. Use Conventional Commits (for example `feat: add pagila setup dag`).

## Secrets

Do not commit secrets.

- Copy `.env.example` to `.env` for Airflow, database, and Snowflake credentials.
- Keep dbt `profiles.yml` outside git (or use a local copy ignored by `.gitignore`).
- Never commit passwords, private keys, or Airbyte tokens.

## Setup

Detailed setup for databases, Airflow, Airbyte, Snowflake roles, and dbt will land in later pull requests. High-level order:

1. Start local Postgres, MySQL, and Airflow with Docker Compose.
2. Run Airflow DAGs that load Pagila and Sakila.
3. Apply Snowflake warehouse, database, schemas, and non-admin roles.
4. Configure Airbyte sources and destinations; replicate into `PAGILA_RAW` and `SAKILA_RAW`.
5. Point Airflow at the `AIRFLOW_DEV` Snowflake role and re-test replication.
6. Initialize and run the `pagila_analytics` dbt project.

## License

Educational / practice repository for the SADA assignment.
