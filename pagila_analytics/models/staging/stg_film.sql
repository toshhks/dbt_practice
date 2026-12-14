with source as (
    select * from {{ source('pagila_raw', 'FILM') }}
),

renamed as (
    select
        film_id::number as film_id,
        title::varchar as title,
        description::varchar as description,
        release_year::number as release_year,
        language_id::number as language_id,
        original_language_id::number as original_language_id,
        rental_duration::number as rental_duration,
        rental_rate::number(10, 2) as rental_rate,
        length::number as length,
        replacement_cost::number(10, 2) as replacement_cost,
        rating::varchar as rating,
        special_features as special_features,
        fulltext::varchar as fulltext,
        last_update::timestamp_ntz as last_update
    from source
)

select * from renamed
