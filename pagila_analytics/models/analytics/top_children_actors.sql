-- Stage 1 #5: top 3 actors in Children films (by distinct films); ties included via RANK

with actor_count as (
    select
        a.first_name,
        a.last_name,
        count(distinct fa.film_id) as appearing_count
    from {{ ref('stg_actor') }} a
    inner join {{ ref('int_film_actor_bridge') }} fa
        on a.actor_id = fa.actor_id
    inner join {{ source('pagila_raw', 'FILM_CATEGORY') }} fc
        on fc.film_id = fa.film_id
    inner join {{ ref('stg_category') }} c
        on c.category_id = fc.category_id
    where c.name = 'Children'
    group by a.actor_id, a.first_name, a.last_name
),

ranked as (
    select
        first_name,
        last_name,
        appearing_count,
        rank() over (order by appearing_count desc) as rnk
    from actor_count
)

select
    first_name,
    last_name,
    appearing_count
from ranked
where rnk <= 3
order by appearing_count desc
