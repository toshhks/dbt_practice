with source as (
    select * from {{ source('pagila_raw', 'RENTAL') }}
),

renamed as (
    select
        rental_id::number as rental_id,
        rental_date::timestamp_ntz as rental_date,
        inventory_id::number as inventory_id,
        customer_id::number as customer_id,
        return_date::timestamp_ntz as return_date,
        staff_id::number as staff_id,
        last_update::timestamp_ntz as last_update
    from source
)

select * from renamed
