with date_bounds as (
    select
        dateadd('day', -1, min(d)) as start_date,
        dateadd('day', 1, max(d)) as end_date
    from (
        select rental_date::date as d from {{ ref('stg_rental') }}
        union all
        select return_date::date as d from {{ ref('stg_rental') }} where return_date is not null
        union all
        select payment_date::date as d from {{ ref('stg_payment') }}
        union all
        select create_date as d from {{ ref('stg_customer') }}
    )
),

spine as (
    select
        dateadd('day', seq4(), b.start_date) as date_day
    from date_bounds b,
        table(generator(rowcount => 10000))
    where dateadd('day', seq4(), b.start_date) <= b.end_date
)

select
    date_day as date_key,
    date_day,
    year(date_day) as year,
    month(date_day) as month,
    day(date_day) as day,
    dayofweek(date_day) as day_of_week,
    dayname(date_day) as day_name,
    weekofyear(date_day) as week_of_year,
    quarter(date_day) as quarter
from spine
