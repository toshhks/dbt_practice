with source as (
    select * from {{ source('pagila_raw', 'INVENTORY') }}
),

renamed as (
    select
        inventory_id::number as inventory_id,
        film_id::number as film_id,
        store_id::number as store_id,
        last_update::timestamp_ntz as last_update
    from source
)

select * from renamed
