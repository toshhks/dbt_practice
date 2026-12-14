with source as (
    select * from {{ source('pagila_raw', 'CATEGORY') }}
),

renamed as (
    select
        category_id::number as category_id,
        name::varchar as name,
        last_update::timestamp_ntz as last_update
    from source
)

select * from renamed
