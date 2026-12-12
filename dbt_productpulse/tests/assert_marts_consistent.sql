select 'sales' as failing_model from {{ ref('mart_sales_monthly') }}
where completed_item_count < 0 or returned_item_count < 0
   or returned_share_of_settled_items < 0 or returned_share_of_settled_items > 1
   or completed_items_missing_price > 0 or completed_items_missing_cost > 0
