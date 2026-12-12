select status, count(*) as order_count
from `bigquery-public-data.thelook_ecommerce.orders`
group by status
order by order_count desc
