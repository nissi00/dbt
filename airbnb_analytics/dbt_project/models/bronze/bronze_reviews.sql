-- Bronze layer: raw ingestion of reviews data
{{ config(materialized='view', schema='bronze') }}

SELECT *
FROM read_csv_auto('/home/claude/airbnb_analytics/reviews.csv', header=true)
