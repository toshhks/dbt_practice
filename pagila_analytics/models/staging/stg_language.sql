with source as (
    select * from {{ source('pagila_raw', 'LANGUAGE') }}
),

renamed as (
    select
        language_id::number as language_id,
        name::varchar as language_name,
        last_update::timestamp_ntz as last_update
    from source
)

select * from renamed
