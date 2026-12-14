-- Business rule: payment amounts must not be negative
select
    payment_id,
    amount
from {{ ref('stg_payment') }}
where amount < 0
