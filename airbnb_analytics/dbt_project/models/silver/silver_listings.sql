-- Silver layer: cleaned listings with enrichment
{{ config(materialized='table', schema='silver') }}

WITH source AS (
    SELECT * FROM {{ ref('bronze_listings') }}
),

cleaned AS (
    SELECT
        CAST(id AS INTEGER)                                 AS listing_id,
        listing_url,
        TRIM(name)                                          AS listing_name,
        TRIM(room_type)                                     AS room_type,
        CAST(host_id AS INTEGER)                            AS host_id,
        TRIM(neighbourhood)                                 AS neighbourhood,
        CAST(price AS DECIMAL(10,2))                        AS price_usd,
        CAST(minimum_nights AS INTEGER)                     AS minimum_nights,
        CAST(number_of_reviews AS INTEGER)                  AS number_of_reviews,
        CAST(availability_365 AS INTEGER)                   AS availability_365,
        CAST(review_scores_rating AS DECIMAL(4,2))          AS review_scores_rating,
        CASE
            WHEN CAST(price AS DECIMAL(10,2)) < 60  THEN 'Budget'
            WHEN CAST(price AS DECIMAL(10,2)) < 120 THEN 'Mid-range'
            WHEN CAST(price AS DECIMAL(10,2)) < 200 THEN 'Premium'
            ELSE 'Luxury'
        END AS price_category,
        CASE
            WHEN CAST(availability_365 AS INTEGER) < 90  THEN 'Low'
            WHEN CAST(availability_365 AS INTEGER) < 270 THEN 'Medium'
            ELSE 'High'
        END AS availability_category
    FROM source
    WHERE id IS NOT NULL
      AND price IS NOT NULL
      AND CAST(price AS DECIMAL(10,2)) > 0
)

SELECT * FROM cleaned
