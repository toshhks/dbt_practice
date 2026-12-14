-- Bridge used by actor/film analytics; staging owns source cleaning.
select
    film_id,
    actor_id
from {{ ref('stg_film_actor') }}
