select
  date(created_at) as event_date,
  clean_event_type as event_type,
  clean_traffic_source as traffic_source,
  count(*) as event_count,
  count(distinct session_id) as distinct_sessions_in_group,
  countif(flag_unidentified_user) as events_without_user_id
from {{ ref('stg_events') }}
where created_at is not null and created_at <= current_timestamp()
group by 1, 2, 3
