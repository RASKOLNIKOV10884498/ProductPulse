select order_item_id
from {{ ref('fct_order_items') }}
where flag_status_mismatch or flag_inventory_product_mismatch
