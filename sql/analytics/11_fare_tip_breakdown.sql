-- ============================================================
-- NYC YELLOW TAXI DATA WAREHOUSE
-- SECTION 4: FARE AND TIP ANALYSIS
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

    COUNT(*) AS total_trips,

    -- Fare and tip components
    ROUND(
        SUM(fare_amount),
        2
    ) AS total_base_fares,

    ROUND(
        SUM(tip_amount),
        2
    ) AS total_tips,

    ROUND(
        SUM(extra),
        2
    ) AS total_extras,

    ROUND(
        SUM(mta_tax),
        2
    ) AS total_mta_tax,

    ROUND(
        SUM(tolls_amount),
        2
    ) AS total_tolls,

    ROUND(
        SUM(improvement_surcharge),
        2
    ) AS total_improvement_surcharge,

    ROUND(
        SUM(congestion_surcharge),
        2
    ) AS total_congestion_surcharge,

    ROUND(
        SUM(airport_fee),
        2
    ) AS total_airport_fees,

    ROUND(
        SUM(cbd_congestion_fee),
        2
    ) AS total_cbd_congestion_fees,

    -- Final trip charges
    ROUND(
        SUM(total_amount),
        2
    ) AS total_trip_charges,

    ROUND(
        SUM(tip_amount)
        / NULLIF(SUM(fare_amount), 0) * 100,
        2
    ) AS tips_as_percentage_of_base_fares

FROM mart.fact_trips

WHERE is_valid_trip_record = TRUE

  AND pickup_datetime >= TIMESTAMP '2025-01-01'

  AND pickup_datetime < TIMESTAMP '2025-06-01'

GROUP BY
    DATE_TRUNC('month', pickup_datetime),
    TO_CHAR(pickup_datetime, 'YYYY-MM')

ORDER BY pickup_month;
