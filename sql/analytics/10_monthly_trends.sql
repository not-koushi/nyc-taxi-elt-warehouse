-- ============================================================
-- NYC YELLOW TAXI DATA WAREHOUSE
-- SECTION 2: MONTHLY TRIP TRENDS
--
-- Source: mart.fact_trips
-- Grain: One row per pickup calendar month
-- Period: January-May 2025
-- Scope: Valid trip records only
-- ============================================================

SELECT

    DATE_TRUNC(
        'month',
        pickup_datetime
    )::DATE AS pickup_month,

    TO_CHAR(
        pickup_datetime,
        'YYYY-MM'
    ) AS month_label,

    -- Demand
    COUNT(*) AS total_trips,

    -- Financial performance
    ROUND(
        SUM(fare_amount),
        2
    ) AS total_base_fares,

    ROUND(
        SUM(tip_amount),
        2
    ) AS total_tips,

    ROUND(
        SUM(total_amount),
        2
    ) AS total_trip_charges,

    ROUND(
        AVG(total_amount),
        2
    ) AS average_trip_charge,

    -- Trip characteristics
    ROUND(
        AVG(trip_distance),
        2
    ) AS average_trip_distance_miles,

    ROUND(
        AVG(trip_duration_minutes),
        2
    ) AS average_trip_duration_minutes

FROM mart.fact_trips

WHERE is_valid_trip_record = TRUE

  AND pickup_datetime >= TIMESTAMP '2025-01-01'

  AND pickup_datetime < TIMESTAMP '2025-06-01'

GROUP BY
    DATE_TRUNC('month', pickup_datetime),
    TO_CHAR(pickup_datetime, 'YYYY-MM')

ORDER BY pickup_month;
