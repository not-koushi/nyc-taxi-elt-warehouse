-- ============================================================
-- NYC YELLOW TAXI DATA WAREHOUSE
-- SECTION 5: INGESTION STATUS
--
-- Source: raw.ingestion_log
-- Grain: Latest ingestion attempt per source file
-- Scope: All recorded source files
-- ============================================================

WITH latest_attempt AS (

    SELECT DISTINCT ON (source_file)

        ingestion_id,
        source_file,
        source_month,
        started_at,
        completed_at,
        status,
        rows_loaded,
        error_message

    FROM raw.ingestion_log

    ORDER BY
        source_file,
        started_at DESC,
        completed_at DESC NULLS LAST

)

SELECT

    ingestion_id,

    source_file,

    source_month,

    UPPER(status) AS ingestion_status,

    rows_loaded,

    started_at,

    completed_at,

    ROUND(
        EXTRACT(
            EPOCH FROM (completed_at - started_at)
        )::NUMERIC,
        2
    ) AS duration_seconds,

    error_message

FROM latest_attempt

ORDER BY source_month;
