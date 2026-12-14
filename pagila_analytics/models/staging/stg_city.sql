with source as (
    select * from {{ source('pagila_raw', 'CITY') }}
),

renamed as (
    select
        city_id::number as city_id,
        city::varchar as city,
        country_id::number as country_id,
        last_update::timestamp_ntz as last_update
    from source
)

select * from renamed
