-- Test: no listing should have a negative price
SELECT listing_id, price_usd
FROM {{ ref('silver_listings') }}
WHERE price_usd < 0
