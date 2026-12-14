-- Stage 1 #3: category with the most payment revenue

select
    c.name,
    sum(p.amount) as total_amount
from {{ ref('stg_category') }} c
inner join {{ source('pagila_raw', 'FILM_CATEGORY') }} fc
    on fc.category_id = c.category_id
inner join {{ ref('stg_film') }} f
    on f.film_id = fc.film_id
inner join {{ ref('stg_inventory') }} i
    on i.film_id = f.film_id
inner join {{ ref('stg_rental') }} r
    on r.inventory_id = i.inventory_id
inner join {{ ref('stg_payment') }} p
    on p.rental_id = r.rental_id
group by c.name
order by total_amount desc
limit 1
