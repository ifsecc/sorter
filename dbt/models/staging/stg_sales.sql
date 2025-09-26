{{ config(materialized='view') }}
select
  cast(order_id as string) as order_id,
  cast(order_date as date) as order_date,
  cast(amount as numeric) as amount,
  trim(country) as country
from `your-gcp-project.mini_dw.stg_sales`
