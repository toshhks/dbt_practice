select
    rental_id,
    rental_date,
    return_date,
    customer_id,
    staff_id,
    inventory_id,
    film_id,
    store_id,
    rental_rate,
    rental_duration,
    rental_hours
from {{ ref('int_rental_facts') }}
