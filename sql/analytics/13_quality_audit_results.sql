-- ============================================================
-- NYC YELLOW TAXI DATA WAREHOUSE
-- SECTION 5: QUALITY AUDIT RESULTS
--
-- Source: quality.audit_results
-- Grain: One row per check in the latest audit run
-- Scope: Latest audit_run_id only
-- ============================================================

WITH latest_audit AS (

    SELECT audit_run_id

    FROM quality.audit_results

    ORDER BY executed_at DESC

    LIMIT 1

)

SELECT

    audit.audit_run_id,

    audit.check_name,

    audit.category,

    UPPER(audit.status) AS status,

    audit.actual_value,

    audit.expected_value,

    audit.details,

    audit.executed_at

FROM quality.audit_results AS audit

INNER JOIN latest_audit AS latest

    ON audit.audit_run_id = latest.audit_run_id

ORDER BY

    CASE UPPER(audit.status)
        WHEN 'FAIL' THEN 1
        WHEN 'WARN' THEN 2
        WHEN 'PASS' THEN 3
        ELSE 4
    END,

    audit.category,

    audit.check_name;
