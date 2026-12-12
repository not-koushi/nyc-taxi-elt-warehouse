-- ============================================================
-- NYC YELLOW TAXI DATA WAREHOUSE
-- SECTION 5: DATA QUALITY OVERVIEW
--
-- Source: mart.fact_trips
-- Grain: One aggregate row for the entire fact table
-- Scope: All fact records, including invalid records
-- ============================================================

SELECT

    -- Overall warehouse volume
    COUNT(*) AS total_fact_records,

    -- Record validity
    COUNT(*) FILTER (
        WHERE is_valid_trip_record IS TRUE
    ) AS valid_trip_records,

    COUNT(*) FILTER (
        WHERE is_valid_trip_record IS FALSE
    ) AS invalid_trip_records,

    ROUND(
        COUNT(*) FILTER (
            WHERE is_valid_trip_record IS TRUE
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS valid_record_percentage,

    ROUND(
        COUNT(*) FILTER (
            WHERE is_valid_trip_record IS FALSE
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS invalid_record_percentage,

    -- Individual quality conditions
    COUNT(*) FILTER (
        WHERE is_valid_trip_time IS FALSE
    ) AS invalid_trip_time_records,

    COUNT(*) FILTER (
        WHERE is_valid_trip_distance IS FALSE
    ) AS invalid_trip_distance_records,

    COUNT(*) FILTER (
        WHERE is_nonnegative_total_amount IS FALSE
    ) AS negative_total_amount_records,

    -- Null quality flags
    COUNT(*) FILTER (
        WHERE is_valid_trip_record IS NULL
    ) AS null_overall_validity_flags,

    COUNT(*) FILTER (
        WHERE is_valid_trip_time IS NULL
    ) AS null_trip_time_flags,

    COUNT(*) FILTER (
        WHERE is_valid_trip_distance IS NULL
    ) AS null_trip_distance_flags,

    COUNT(*) FILTER (
        WHERE is_nonnegative_total_amount IS NULL
    ) AS null_total_amount_flags

FROM mart.fact_trips;
