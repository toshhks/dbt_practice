with film_actor as (
    select
        actor_id::number as actor_id,
        film_id::number as film_id
    from {{ source('pagila_raw', 'FILM_ACTOR') }}
)

select
    film_id,
    actor_id
from film_actor
