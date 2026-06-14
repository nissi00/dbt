-- Bronze layer: raw ingestion of listings data
{{ config(materialized='view', schema='bronze') }}

SELECT *
FROM read_csv_auto('/home/claude/airbnb_analytics/listings.csv', header=true)
