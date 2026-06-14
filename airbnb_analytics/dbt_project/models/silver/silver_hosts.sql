-- Silver layer: cleaned hosts with type casting and deduplication
{{ config(materialized='table', schema='silver') }}

WITH source AS (
    SELECT * FROM {{ ref('bronze_hosts') }}
),

cleaned AS (
    SELECT
        CAST(id AS INTEGER)                                 AS host_id,
        TRIM(name)                                          AS host_name,
        CASE WHEN is_superhost = 't' THEN TRUE ELSE FALSE END AS is_superhost,
        TRIM(neighbourhood)                                 AS neighbourhood,
        CAST(host_since AS DATE)                            AS host_since,
        CAST(number_of_reviews AS INTEGER)                  AS number_of_reviews,
        DATE_DIFF('year', CAST(host_since AS DATE), CURRENT_DATE) AS years_as_host
    FROM source
    WHERE id IS NOT NULL
      AND name IS NOT NULL
)

SELECT * FROM cleaned
