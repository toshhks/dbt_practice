-- Stage 1 #6: active/inactive customers per city (active = customer.active = 1)
-- Cities without customers stay in the result (LEFT JOIN)

select
    c.city,
    coalesce(sum(cust.active), 0) as active_users,
    count(cust.customer_id) - coalesce(sum(cust.active), 0) as inactive_users
from {{ ref('stg_city') }} c
left join {{ ref('stg_address') }} a
    on c.city_id = a.city_id
left join {{ ref('stg_customer') }} cust
    on cust.address_id = a.address_id
group by c.city_id, c.city
order by inactive_users desc, c.city
