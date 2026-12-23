{# Small cross-database helpers so the same models run on DuckDB, PostgreSQL and Snowflake. #}
{% macro date_key(ts_col) -%}
  {%- if target.type == 'snowflake' -%} cast(to_char(cast({{ ts_col }} as date), 'YYYYMMDD') as integer)
  {%- elif target.type == 'postgres' -%} cast(to_char(cast({{ ts_col }} as date), 'YYYYMMDD') as integer)
  {%- else -%} cast(strftime(cast({{ ts_col }} as date), '%Y%m%d') as integer)
  {%- endif -%}
{%- endmacro %}

{% macro month_name(d) -%}
  {%- if target.type in ('snowflake', 'postgres') -%} to_char({{ d }}, 'Mon')
  {%- else -%} strftime({{ d }}, '%b')
  {%- endif -%}
{%- endmacro %}

{% macro date_spine(start_expr, end_expr) -%}
  {%- if target.type == 'postgres' -%}
    select cast(g as date) as date_day from generate_series({{ start_expr }}, {{ end_expr }}, interval '1 day') g
  {%- elif target.type == 'snowflake' -%}
    select dateadd(day, seq4(), {{ start_expr }}) as date_day
    from table(generator(rowcount => 2000)) qualify date_day <= {{ end_expr }}
  {%- else -%}
    select cast(generate_series as date) as date_day from generate_series({{ start_expr }}, {{ end_expr }}, interval 1 day)
  {%- endif -%}
{%- endmacro %}
