with source as (
    select * from {{ source('pagila_raw', 'CUSTOMER') }}
),

renamed as (
    select
        customer_id::number as customer_id,
        store_id::number as store_id,
        first_name::varchar as first_name,
        last_name::varchar as last_name,
        email::varchar as email,
        address_id::number as address_id,
        activebool::boolean as activebool,
        create_date::date as create_date,
        last_update::timestamp_ntz as last_update,
        active::number as active
    from source
)

select * from renamed
