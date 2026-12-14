-- Stage 1 #1: number of movies in each category, descending

select
    c.name,
    count(fc.film_id) as film_count
from {{ ref('stg_category') }} c
inner join {{ source('pagila_raw', 'FILM_CATEGORY') }} fc
    on fc.category_id = c.category_id
group by c.name
order by film_count desc
