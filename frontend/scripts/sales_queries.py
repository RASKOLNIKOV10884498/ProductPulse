"""Sales-leader evidence and simulated order examples; no customer identifiers."""

BASE = '''
with cohort as (
 select i.*, extract(year from i.order_created_at) as order_year,
  i.is_completed_as_of_query as completed,
  i.is_returned_as_of_query as returned
 from `productpulse-model.productpulse_clean.fct_order_items` i
 where i.order_created_at >= timestamp('2024-01-01') and i.order_created_at <= @asof
), category_totals as (
 select order_year,category,countif(completed) as completed_items,countif(returned) as returned_items,
  round(sum(if(completed,sale_price,0)),2) as sales_value
 from cohort group by 1,2
), leaders as (
 select * from category_totals where sales_value>0
 qualify row_number() over(partition by order_year order by sales_value desc,category)=1
)
'''

QUERIES = {
 'sales_leaders': BASE + '''select * from leaders order by order_year''',
 'sales_leader_brands': BASE + '''
 select c.order_year,c.category,coalesce(c.brand,'Unknown') as brand,
  countif(c.completed) as completed_items,countif(c.returned) as returned_items,
  round(sum(if(c.completed,c.sale_price,0)),2) as sales_value
 from cohort c join leaders l on c.order_year=l.order_year and c.category=l.category
 group by 1,2,3 having completed_items>0
 qualify row_number() over(partition by c.order_year order by sales_value desc,brand)<=8
 order by c.order_year,sales_value desc,brand
 ''',
 'sales_leader_products': BASE + '''
 , products as (
 select c.order_year,c.category,c.product_id,p.product_name,coalesce(c.brand,'Unknown') as brand,
  countif(c.completed) as completed_items,countif(c.returned) as returned_items,
  round(sum(if(c.completed,c.sale_price,0)),2) as sales_value
 from cohort c join leaders l on c.order_year=l.order_year and c.category=l.category
 left join `productpulse-model.productpulse_clean.dim_products` p using(product_id)
 group by 1,2,3,4,5 having completed_items>0
 qualify row_number() over(partition by c.order_year order by sales_value desc,c.product_id)<=6
 ), examples as (
 select c.order_year,c.product_id,c.order_id,c.order_item_id,
  date(c.order_created_at) as order_date,date(c.delivered_at) as delivered_date,
  round(c.sale_price,2) as item_value,c.flag_item_created_before_order
 from cohort c join products p on c.order_year=p.order_year and c.product_id=p.product_id
 where c.completed
 qualify row_number() over(partition by c.order_year,c.product_id order by c.order_created_at,c.order_item_id)=1
 )
 select p.*,e.order_id,e.order_item_id,e.order_date,e.delivered_date,e.item_value,e.flag_item_created_before_order
 from products p left join examples e using(order_year,product_id)
 order by p.order_year,p.sales_value desc,p.product_id
 '''
}
