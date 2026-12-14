with source as (
    select * from {{ source('pagila_raw', 'ACTOR') }}
),

renamed as (
    select
        actor_id::number as actor_id,
        first_name::varchar as first_name,
        last_name::varchar as last_name,
        last_update::timestamp_ntz as last_update
    from source
)

select * from renamed
