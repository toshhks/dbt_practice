with customer as (
    select * from {{ ref('stg_customer') }}
),

address as (
    select * from {{ ref('stg_address') }}
),

city as (
    select * from {{ ref('stg_city') }}
)

select
    c.customer_id,
    c.store_id,
    c.first_name,
    c.last_name,
    c.email,
    c.activebool,
    c.active,
    c.create_date,
    a.address_id,
    a.address,
    a.address2,
    a.district,
    a.postal_code,
    a.phone,
    ci.city_id,
    ci.city,
    ci.country_id
from customer c
left join address a on c.address_id = a.address_id
left join city ci on a.city_id = ci.city_id
