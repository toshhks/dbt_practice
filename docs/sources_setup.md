# Source databases setup

## Prerequisites

- Docker and Docker Compose
- Free ports from `.env` (defaults in this repo often use `5433`, `3307`, `8080` when local `5432`/`3306` are already taken)

## Configure

Create a local `.env` in the repository root (do not commit it) with Postgres, MySQL, and Airflow port values.

## Start services

```bash
docker compose up -d --build
```

Airflow UI: http://localhost:8080

Default UI login (from `.env`):

- username: `admin`
- password: `admin`

## Load Pagila and Sakila

1. Open the Airflow UI.
2. Unpause and trigger `setup_pagila`.
3. Unpause and trigger `setup_sakila`.

Both DAGs download pinned archives, verify SHA-256 checksums from `scripts/checksums.txt`, load schema and data when empty, then check row counts from `scripts/expected_counts.json`.

Re-running a DAG after a successful load skips the insert step and still verifies counts.

## Manual checks

```bash
docker compose exec postgres psql -U pagila -d pagila -c "\dt"
docker compose exec postgres psql -U pagila -d pagila -c "SELECT count(*) FROM film;"

docker compose exec mysql mysql -usakila -psakila sakila -e "SHOW TABLES;"
docker compose exec mysql mysql -usakila -psakila sakila -e "SELECT count(*) FROM film;"
```
