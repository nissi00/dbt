-- Gold: monthly review trends
{{ config(materialized='table', schema='gold') }}

WITH reviews AS (SELECT * FROM {{ ref('silver_reviews') }}),
     listings AS (SELECT * FROM {{ ref('silver_listings') }})

SELECT
    r.review_year,
    r.review_month,
    COUNT(r.review_id)                                      AS total_reviews,
    COUNT(DISTINCT r.listing_id)                            AS active_listings,
    AVG(l.price_usd)                                        AS avg_price,
    COUNT(CASE WHEN r.sentiment = 'positive' THEN 1 END)    AS positive_reviews,
    COUNT(CASE WHEN r.sentiment = 'negative' THEN 1 END)    AS negative_reviews,
    COUNT(CASE WHEN r.is_full_moon_review THEN 1 END)       AS full_moon_reviews
FROM reviews r
LEFT JOIN listings l ON r.listing_id = l.listing_id
GROUP BY 1, 2
ORDER BY 1, 2
