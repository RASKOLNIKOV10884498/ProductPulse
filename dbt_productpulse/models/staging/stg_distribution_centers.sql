select
  *,
  nullif(trim(name), '') as clean_name
from {{ source('thelook', 'distribution_centers') }}
