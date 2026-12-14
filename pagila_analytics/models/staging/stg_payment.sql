with source as (
    select * from {{ source('pagila_raw', 'PAYMENT') }}
),

renamed as (
    select
        payment_id::number as payment_id,
        customer_id::number as customer_id,
        staff_id::number as staff_id,
        rental_id::number as rental_id,
        amount::number(10, 2) as amount,
        payment_date::timestamp_ntz as payment_date
    from source
)

select * from renamed
