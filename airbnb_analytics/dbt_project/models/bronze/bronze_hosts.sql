-- Bronze layer: raw ingestion of hosts data
{{ config(materialized='view', schema='bronze') }}

SELECT *
FROM read_csv_auto('/home/claude/airbnb_analytics/hosts.csv', header=true)
