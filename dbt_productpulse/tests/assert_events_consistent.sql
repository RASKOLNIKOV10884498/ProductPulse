select event_date from {{ ref('mart_events_daily') }}
where distinct_sessions_in_group > event_count or events_without_user_id > event_count
