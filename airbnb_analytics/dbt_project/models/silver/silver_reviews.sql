-- Silver layer: cleaned reviews with full moon flag
{{ config(materialized='table', schema='silver') }}

WITH source AS (
    SELECT * FROM {{ ref('bronze_reviews') }}
),

full_moons AS (
    SELECT CAST(full_moon_date AS DATE) AS full_moon_date
    FROM {{ ref('seed_full_moon_dates') }}
),

cleaned AS (
    SELECT
        CAST(r.id AS INTEGER)                               AS review_id,
        CAST(r.listing_id AS INTEGER)                       AS listing_id,
        CAST(r.reviewer_id AS INTEGER)                      AS reviewer_id,
        CAST(r.date AS DATE)                                AS review_date,
        EXTRACT(YEAR FROM CAST(r.date AS DATE))             AS review_year,
        EXTRACT(MONTH FROM CAST(r.date AS DATE))            AS review_month,
        TRIM(r.comments)                                    AS comments,
        TRIM(r.sentiment)                                   AS sentiment,
        CASE WHEN fm.full_moon_date IS NOT NULL THEN TRUE ELSE FALSE END AS is_full_moon_review
    FROM source r
    LEFT JOIN full_moons fm
        ON CAST(r.date AS DATE) BETWEEN fm.full_moon_date - 1 AND fm.full_moon_date + 1
    WHERE r.id IS NOT NULL
)

SELECT * FROM cleaned
