-- Gold: analyse de l'impact des nuits de pleine lune sur les avis
{{ config(materialized='table', schema='gold') }}

WITH reviews AS (SELECT * FROM {{ ref('silver_reviews') }}),

base AS (
    SELECT
        is_full_moon_review,
        sentiment,
        review_year,
        COUNT(*) AS review_count
    FROM reviews
    GROUP BY 1, 2, 3
),

totals AS (
    SELECT is_full_moon_review, review_year, SUM(review_count) AS period_total
    FROM base
    GROUP BY 1, 2
)

SELECT
    b.is_full_moon_review,
    b.sentiment,
    b.review_year,
    b.review_count,
    ROUND(b.review_count * 100.0 / t.period_total, 2) AS pct_of_period
FROM base b
JOIN totals t ON b.is_full_moon_review = t.is_full_moon_review AND b.review_year = t.review_year
ORDER BY b.is_full_moon_review, b.review_year, b.sentiment
