{% macro rental_hours(start_ts, end_ts) -%}
  datediff('second', {{ start_ts }}, {{ end_ts }}) / 3600.0
{%- endmacro %}
