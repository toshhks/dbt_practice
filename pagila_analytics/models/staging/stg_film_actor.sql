with source as (
    select * from {{ source('pagila_raw', 'FILM_ACTOR') }}
),

renamed as (
    select
        actor_id::number as actor_id,
        film_id::number as film_id,
        last_update::timestamp_ntz as last_update
    from source
)

select * from renamed
