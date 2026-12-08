-- ============================================================
-- NYC YELLOW TAXI DATA WAREHOUSE
-- SECTION 1: EXECUTIVE OVERVIEW
--
-- Source: mart.fact_trips
-- Grain: One aggregate row for all valid trips
-- Scope: is_valid_trip_record = TRUE
-- ============================================================

SELECT

    -- Volume
    COUNT(*) AS valid_trips,

    COUNT(DISTINCT source_file) AS source_files_processed,

    -- Trip characteristics
    ROUND(
        AVG(trip_distance),
        2
    ) AS average_trip_distance_miles,

    ROUND(
        AVG(trip_duration_minutes),
        2
    ) AS average_trip_duration_minutes,

    ROUND(
        AVG(passenger_count),
        2
    ) AS average_passenger_count,

    -- Financial metrics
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

    -- Tip contribution relative to total trip charges
    ROUND(
        SUM(tip_amount)
        / NULLIF(SUM(total_amount), 0) * 100,
        2
    ) AS tip_percentage

FROM mart.fact_trips

WHERE is_valid_trip_record = TRUE;
