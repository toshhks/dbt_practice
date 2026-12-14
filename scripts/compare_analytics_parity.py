#!/usr/bin/env python3
"""Compare Stage 1 analytics results: local Pagila Postgres vs Snowflake dbt views."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import psycopg2
import snowflake.connector

ROOT = Path(__file__).resolve().parents[1]


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())


QUERIES_PG = {
    "film_category_distribution": """
        SELECT c.name, COUNT(fc.film_id) AS film_count
        FROM category c
        JOIN film_category fc ON fc.category_id = c.category_id
        GROUP BY c.name
        ORDER BY film_count DESC, c.name
    """,
    "top_rented_actors": """
        SELECT a.first_name, a.last_name, COUNT(r.rental_id) AS rent_count
        FROM actor a
        JOIN film_actor fa ON a.actor_id = fa.actor_id
        JOIN inventory i ON i.film_id = fa.film_id
        JOIN rental r ON r.inventory_id = i.inventory_id
        GROUP BY a.actor_id, a.first_name, a.last_name
        ORDER BY rent_count DESC, a.first_name, a.last_name
        LIMIT 10
    """,
    "highest_revenue_category": """
        SELECT c.name, SUM(p.amount) AS total_amount
        FROM category c
        JOIN film_category fc ON fc.category_id = c.category_id
        JOIN film f ON f.film_id = fc.film_id
        JOIN inventory i ON i.film_id = f.film_id
        JOIN rental r ON r.inventory_id = i.inventory_id
        JOIN payment p ON p.rental_id = r.rental_id
        GROUP BY c.name
        ORDER BY total_amount DESC
        LIMIT 1
    """,
    "films_not_in_inventory": """
        SELECT f.title
        FROM film f
        WHERE NOT EXISTS (
            SELECT 1 FROM inventory i WHERE i.film_id = f.film_id
        )
        ORDER BY f.title
    """,
    "top_children_actors": """
        WITH actor_count AS (
            SELECT a.first_name, a.last_name, COUNT(DISTINCT fa.film_id) AS appearing_count
            FROM actor a
            JOIN film_actor fa ON a.actor_id = fa.actor_id
            JOIN film_category fc ON fc.film_id = fa.film_id
            JOIN category c ON c.category_id = fc.category_id
            WHERE c.name = 'Children'
            GROUP BY a.actor_id, a.first_name, a.last_name
        ),
        ranked AS (
            SELECT first_name, last_name, appearing_count,
                   RANK() OVER (ORDER BY appearing_count DESC) AS rnk
            FROM actor_count
        )
        SELECT first_name, last_name, appearing_count
        FROM ranked
        WHERE rnk <= 3
        ORDER BY appearing_count DESC, first_name, last_name
    """,
    "customer_distribution_by_city": """
        SELECT
            c.city,
            COALESCE(SUM(cust.active), 0) AS active_users,
            COUNT(cust.customer_id) - COALESCE(SUM(cust.active), 0) AS inactive_users
        FROM city c
        LEFT JOIN address a ON c.city_id = a.city_id
        LEFT JOIN customer cust ON cust.address_id = a.address_id
        GROUP BY c.city_id, c.city
        ORDER BY inactive_users DESC, c.city
    """,
    "category_rental_hours_analysis": """
        WITH city_category_hours AS (
            SELECT
                c.city_id,
                c.city,
                cat.name AS category,
                SUM(EXTRACT(EPOCH FROM (r.return_date - r.rental_date)) / 3600.0) AS total_rental_hours
            FROM city c
            JOIN address addr ON addr.city_id = c.city_id
            JOIN customer cust ON cust.address_id = addr.address_id
            JOIN rental r ON r.customer_id = cust.customer_id
            JOIN inventory i ON i.inventory_id = r.inventory_id
            JOIN film_category fc ON fc.film_id = i.film_id
            JOIN category cat ON cat.category_id = fc.category_id
            WHERE r.return_date IS NOT NULL
              AND (c.city ILIKE 'a%' OR c.city LIKE '%-%')
            GROUP BY c.city_id, c.city, cat.category_id, cat.name
        ),
        ranked AS (
            SELECT city, category, total_rental_hours,
                   RANK() OVER (PARTITION BY city_id ORDER BY total_rental_hours DESC) AS rnk
            FROM city_category_hours
        )
        SELECT city, category, ROUND(total_rental_hours::numeric, 2) AS total_rental_hours
        FROM ranked
        WHERE rnk = 1
        ORDER BY city
    """,
}

QUERIES_SF = {
    "film_category_distribution": """
        select name, film_count
        from SADA.ANALYTICS.FILM_CATEGORY_DISTRIBUTION
        order by film_count desc, name
    """,
    "top_rented_actors": """
        select first_name, last_name, rent_count
        from SADA.ANALYTICS.TOP_RENTED_ACTORS
        order by rent_count desc, first_name, last_name
    """,
    "highest_revenue_category": """
        select name, total_amount
        from SADA.ANALYTICS.HIGHEST_REVENUE_CATEGORY
        order by total_amount desc
        limit 1
    """,
    "films_not_in_inventory": """
        select title
        from SADA.ANALYTICS.FILMS_NOT_IN_INVENTORY
        order by title
    """,
    "top_children_actors": """
        select first_name, last_name, appearing_count
        from SADA.ANALYTICS.TOP_CHILDREN_ACTORS
        order by appearing_count desc, first_name, last_name
    """,
    "customer_distribution_by_city": """
        select city, active_users, inactive_users
        from SADA.ANALYTICS.CUSTOMER_DISTRIBUTION_BY_CITY
        order by inactive_users desc, city
    """,
    "category_rental_hours_analysis": """
        select city, category, total_rental_hours
        from SADA.ANALYTICS.CATEGORY_RENTAL_HOURS_ANALYSIS
        order by city
    """,
}


def norm_row(row):
    out = []
    for v in row:
        if isinstance(v, float):
            out.append(round(float(v), 2))
        elif hasattr(v, "as_tuple"):  # Decimal
            out.append(round(float(v), 2))
        else:
            out.append(v)
    return tuple(out)


def fetch_pg(cur, sql: str):
    cur.execute(sql)
    return [norm_row(r) for r in cur.fetchall()]


def fetch_sf(cur, sql: str):
    cur.execute(sql)
    return [norm_row(r) for r in cur.fetchall()]


def main() -> int:
    load_dotenv(ROOT / ".env")

    pg = psycopg2.connect(
        host="127.0.0.1",
        port=int(os.environ.get("POSTGRES_PORT", "5433")),
        dbname=os.environ.get("POSTGRES_DB", "pagila"),
        user=os.environ.get("POSTGRES_USER", "pagila"),
        password=os.environ.get("POSTGRES_PASSWORD", "pagila"),
    )
    sf = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        role=os.environ.get("SNOWFLAKE_DBT_ROLE", "DBT_DEV"),
        warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
        database=os.environ["SNOWFLAKE_DATABASE"],
    )

    failed = 0
    with pg.cursor() as pgc, sf.cursor() as sfc:
        for name in QUERIES_PG:
            # Sort with Python so PG vs Snowflake collation cannot falsely fail parity
            pg_rows = sorted(fetch_pg(pgc, QUERIES_PG[name]))
            sf_rows = sorted(fetch_sf(sfc, QUERIES_SF[name]))
            if pg_rows == sf_rows:
                print(f"OK  {name}: {len(pg_rows)} rows")
            else:
                failed += 1
                print(f"FAIL {name}")
                print(f"  pg rows={len(pg_rows)} sf rows={len(sf_rows)}")
                # show first mismatch
                for i, (a, b) in enumerate(zip(pg_rows, sf_rows)):
                    if a != b:
                        print(f"  first diff at {i}: pg={a} sf={b}")
                        break
                if len(pg_rows) != len(sf_rows):
                    print(f"  length mismatch")
                only_pg = set(pg_rows) - set(sf_rows)
                only_sf = set(sf_rows) - set(pg_rows)
                if only_pg:
                    print(f"  only_pg sample: {list(only_pg)[:3]}")
                if only_sf:
                    print(f"  only_sf sample: {list(only_sf)[:3]}")

    pg.close()
    sf.close()
    if failed:
        print(f"\n{failed} analytics model(s) differ from Postgres Pagila")
        return 1
    print("\nAll 7 analytics results match Postgres Pagila")
    return 0


if __name__ == "__main__":
    sys.exit(main())
