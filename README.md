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
- `fix: exclude payment partitions from airbyte sync`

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
