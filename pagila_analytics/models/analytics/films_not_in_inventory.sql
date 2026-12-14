-- Stage 1 #4: film titles with no inventory rows

select
    f.title
from {{ ref('stg_film') }} f
where not exists (
    select 1
    from {{ ref('stg_inventory') }} i
    where i.film_id = f.film_id
)
