-- Stage 1 #2: top 10 actors by rental count

select
    a.first_name,
    a.last_name,
    count(r.rental_id) as rent_count
from {{ ref('stg_actor') }} a
inner join {{ ref('int_film_actor_bridge') }} fa
    on a.actor_id = fa.actor_id
inner join {{ ref('stg_inventory') }} i
    on i.film_id = fa.film_id
inner join {{ ref('stg_rental') }} r
    on r.inventory_id = i.inventory_id
group by a.actor_id, a.first_name, a.last_name
order by rent_count desc
limit 10
