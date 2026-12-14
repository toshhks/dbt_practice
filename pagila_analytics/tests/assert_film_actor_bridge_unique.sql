-- Composite uniqueness for film/actor bridge (no dbt_utils required)
select
    film_id,
    actor_id,
    count(*) as row_count
from {{ ref('int_film_actor_bridge') }}
group by 1, 2
having count(*) > 1
