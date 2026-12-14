with rental as (
    select * from {{ ref('stg_rental') }}
),

inventory as (
    select * from {{ ref('stg_inventory') }}
),

film as (
    select * from {{ ref('stg_film') }}
)

select
    r.rental_id,
    r.rental_date,
    r.return_date,
    r.customer_id,
    r.staff_id,
    r.inventory_id,
    i.film_id,
    i.store_id,
    f.title as film_title,
    f.rental_rate,
    f.rental_duration,
    datediff(
        'hour',
        r.rental_date,
        r.return_date
    ) as rental_hours
from rental r
inner join inventory i on r.inventory_id = i.inventory_id
inner join film f on i.film_id = f.film_id
