-- Stage 1 #7: top category by rental hours for cities starting with "a"/"A" or containing "-"

with city_category_hours as (
    select
        c.city_id,
        c.city,
        cat.name as category,
        sum(
            datediff('second', r.rental_date, r.return_date) / 3600.0
        ) as total_rental_hours
    from {{ ref('stg_city') }} c
    inner join {{ ref('stg_address') }} addr
        on addr.city_id = c.city_id
    inner join {{ ref('stg_customer') }} cust
        on cust.address_id = addr.address_id
    inner join {{ ref('stg_rental') }} r
        on r.customer_id = cust.customer_id
    inner join {{ ref('stg_inventory') }} i
        on i.inventory_id = r.inventory_id
    inner join {{ source('pagila_raw', 'FILM_CATEGORY') }} fc
        on fc.film_id = i.film_id
    inner join {{ ref('stg_category') }} cat
        on cat.category_id = fc.category_id
    where r.return_date is not null
      and (
          c.city ilike 'a%'
          or c.city like '%-%'
      )
    group by c.city_id, c.city, cat.category_id, cat.name
),

ranked as (
    select
        city,
        category,
        total_rental_hours,
        rank() over (
            partition by city_id
            order by total_rental_hours desc
        ) as rnk
    from city_category_hours
)

select
    city,
    category,
    round(total_rental_hours, 2) as total_rental_hours
from ranked
where rnk = 1
order by city
