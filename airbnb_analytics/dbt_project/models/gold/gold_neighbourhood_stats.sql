-- Gold: neighbourhood-level market analysis
{{ config(materialized='table', schema='gold') }}

WITH listings AS (SELECT * FROM {{ ref('silver_listings') }}),
     reviews AS (SELECT * FROM {{ ref('silver_reviews') }})

SELECT
    l.neighbourhood,
    COUNT(DISTINCT l.listing_id)                            AS total_listings,
    AVG(l.price_usd)                                        AS avg_price,
    MIN(l.price_usd)                                        AS min_price,
    MAX(l.price_usd)                                        AS max_price,
    AVG(l.review_scores_rating)                             AS avg_rating,
    SUM(l.number_of_reviews)                                AS total_reviews,
    AVG(l.availability_365)                                 AS avg_availability,
    COUNT(DISTINCT l.host_id)                               AS unique_hosts,
    COUNT(DISTINCT CASE WHEN l.room_type='Entire home/apt' THEN l.listing_id END) AS entire_homes,
    COUNT(DISTINCT CASE WHEN l.room_type='Private room' THEN l.listing_id END) AS private_rooms
FROM listings l
LEFT JOIN reviews r ON l.listing_id = r.listing_id
GROUP BY 1
ORDER BY avg_rating DESC
