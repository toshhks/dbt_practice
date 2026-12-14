select
    actor_id,
    first_name,
    last_name,
    first_name || ' ' || last_name as full_name,
    last_update
from {{ ref('stg_actor') }}
