with film as (
    select * from {{ ref('stg_film') }}
),

film_category as (
    select
        film_id::number as film_id,
        category_id::number as category_id
    from {{ source('pagila_raw', 'FILM_CATEGORY') }}
),

category as (
    select * from {{ ref('stg_category') }}
),

language as (
    select
        language_id::number as language_id,
        name::varchar as language_name
    from {{ source('pagila_raw', 'LANGUAGE') }}
)

select
    f.film_id,
    f.title,
    f.description,
    f.release_year,
    f.language_id,
    l.language_name,
    f.original_language_id,
    f.rental_duration,
    f.rental_rate,
    f.length,
    f.replacement_cost,
    f.rating,
    f.special_features,
    fc.category_id,
    c.name as category_name,
    f.last_update
from film f
left join film_category fc on f.film_id = fc.film_id
left join category c on fc.category_id = c.category_id
left join language l on f.language_id = l.language_id
