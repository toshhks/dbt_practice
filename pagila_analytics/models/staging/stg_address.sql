with source as (
    select * from {{ source('pagila_raw', 'ADDRESS') }}
),

renamed as (
    select
        address_id::number as address_id,
        address::varchar as address,
        address2::varchar as address2,
        district::varchar as district,
        city_id::number as city_id,
        postal_code::varchar as postal_code,
        phone::varchar as phone,
        last_update::timestamp_ntz as last_update
    from source
)

select * from renamed
