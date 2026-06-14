-- Gold: host-level KPIs
{{ config(materialized='table', schema='gold') }}

WITH hosts AS (SELECT * FROM {{ ref('silver_hosts') }}),
     listings AS (SELECT * FROM {{ ref('silver_listings') }}),
     reviews AS (SELECT * FROM {{ ref('silver_reviews') }})

SELECT
    h.host_id,
    h.host_name,
    h.neighbourhood,
    h.is_superhost,
    h.years_as_host,
    COUNT(DISTINCT l.listing_id)                            AS total_listings,
    AVG(l.price_usd)                                        AS avg_price,
    AVG(l.review_scores_rating)                             AS avg_rating,
    SUM(l.number_of_reviews)                                AS total_reviews,
    AVG(l.availability_365)                                 AS avg_availability
FROM hosts h
LEFT JOIN listings l ON h.host_id = l.host_id
LEFT JOIN reviews r ON l.listing_id = r.listing_id
GROUP BY 1,2,3,4,5
