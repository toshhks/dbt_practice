with source as (
    select * from {{ source('pagila_raw', 'FILM_CATEGORY') }}
),

renamed as (
    select
        film_id::number as film_id,
        category_id::number as category_id,
        last_update::timestamp_ntz as last_update
    from source
)

select * from renamed
