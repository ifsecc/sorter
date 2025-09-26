{{ config(materialized='table', unique_key='order_id', incremental_strategy='merge') }}

select * from {{ ref('stg_sales') }}
{% if is_incremental() %}
where order_date >= date_sub(current_date(), interval 30 day)
{% endif %}
