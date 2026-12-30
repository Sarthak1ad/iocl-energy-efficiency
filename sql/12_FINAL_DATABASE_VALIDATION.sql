-- =============================================================================
-- 12_FINAL_DATABASE_VALIDATION.sql
-- IOCL Guwahati Refinery EII & Throughput Portal (MySQL 8.0)
-- Read-only validation suite covering all Section 7 checks.
-- =============================================================================
USE iocl_energy_portal;

-- 1. Total records in each table
SELECT 'unit_master' AS table_name, COUNT(*) AS row_count FROM unit_master
UNION ALL SELECT 'equipment_master', COUNT(*) FROM equipment_master
UNION ALL SELECT 'parameter_master', COUNT(*) FROM parameter_master
UNION ALL SELECT 'kpi_master', COUNT(*) FROM kpi_master
UNION ALL SELECT 'tag_master', COUNT(*) FROM tag_master
UNION ALL SELECT 'tag_readings', COUNT(*) FROM tag_readings
UNION ALL SELECT 'operational_readings', COUNT(*) FROM operational_readings
UNION ALL SELECT 'energy_consumption', COUNT(*) FROM energy_consumption
UNION ALL SELECT 'kpi_results', COUNT(*) FROM kpi_results
UNION ALL SELECT 'kpi_targets', COUNT(*) FROM kpi_targets
ORDER BY table_name;

-- 2. Authoritative PHD tags represented & breakdown by tag_type / verification_status
SELECT
  COUNT(*) AS total_tags_in_db,
  SUM(tag_type = 'PHD') AS physical_phd_tags,
  SUM(tag_type = 'Calculated_Expression') AS calculated_expression_tags,
  SUM(is_active = 1) AS active_tags
FROM tag_master;

SELECT verification_status, COUNT(*) AS tag_count
FROM tag_master
GROUP BY verification_status
ORDER BY tag_count DESC;

-- 3. Exact and case-insensitive duplicate tags in tag_master
SELECT tag_name, COUNT(*) AS cnt
FROM tag_master
GROUP BY tag_name
HAVING COUNT(*) > 1;

SELECT LOWER(TRIM(tag_name)) AS normalized_tag_name, COUNT(*) AS cnt
FROM tag_master
GROUP BY LOWER(TRIM(tag_name))
HAVING COUNT(*) > 1;

-- 4-7. NULL mapping counts and complete mappings in tag_master
SELECT
  COUNT(*) AS total_tags,
  SUM(unit_id IS NULL) AS null_unit_id,
  SUM(equipment_id IS NULL) AS null_equipment_id,
  SUM(parameter_id IS NULL) AS null_parameter_id,
  SUM(unit_id IS NOT NULL AND equipment_id IS NOT NULL AND parameter_id IS NOT NULL) AS complete_mappings,
  SUM(unit_id IS NOT NULL OR equipment_id IS NOT NULL OR parameter_id IS NOT NULL) AS at_least_one_mapping
FROM tag_master;

-- 8. Orphaned foreign-key references across all child tables
SELECT 'equipment_master.unit_id' AS fk_check, COUNT(*) AS orphan_count
FROM equipment_master e LEFT JOIN unit_master u ON e.unit_id = u.unit_id WHERE u.unit_id IS NULL
UNION ALL
SELECT 'tag_master.unit_id', COUNT(*)
FROM tag_master t LEFT JOIN unit_master u ON t.unit_id = u.unit_id WHERE t.unit_id IS NOT NULL AND u.unit_id IS NULL
UNION ALL
SELECT 'tag_master.equipment_id', COUNT(*)
FROM tag_master t LEFT JOIN equipment_master e ON t.equipment_id = e.equipment_id WHERE t.equipment_id IS NOT NULL AND e.equipment_id IS NULL
UNION ALL
SELECT 'tag_master.parameter_id', COUNT(*)
FROM tag_master t LEFT JOIN parameter_master p ON t.parameter_id = p.parameter_id WHERE t.parameter_id IS NOT NULL AND p.parameter_id IS NULL
UNION ALL
SELECT 'tag_readings.tag_id', COUNT(*)
FROM tag_readings tr LEFT JOIN tag_master tm ON tr.tag_id = tm.tag_id WHERE tm.tag_id IS NULL
UNION ALL
SELECT 'operational_readings.parameter_id', COUNT(*)
FROM operational_readings o LEFT JOIN parameter_master p ON o.parameter_id = p.parameter_id WHERE o.parameter_id IS NOT NULL AND p.parameter_id IS NULL
UNION ALL
SELECT 'operational_readings.unit_id', COUNT(*)
FROM operational_readings o LEFT JOIN unit_master u ON o.unit_id = u.unit_id WHERE o.unit_id IS NOT NULL AND u.unit_id IS NULL
UNION ALL
SELECT 'energy_consumption.unit_id', COUNT(*)
FROM energy_consumption ec LEFT JOIN unit_master u ON ec.unit_id = u.unit_id WHERE ec.unit_id IS NOT NULL AND u.unit_id IS NULL
UNION ALL
SELECT 'kpi_results.kpi_id', COUNT(*)
FROM kpi_results kr LEFT JOIN kpi_master km ON kr.kpi_id = km.kpi_id WHERE km.kpi_id IS NULL
UNION ALL
SELECT 'kpi_results.unit_id', COUNT(*)
FROM kpi_results kr LEFT JOIN unit_master u ON kr.unit_id = u.unit_id WHERE kr.unit_id IS NOT NULL AND u.unit_id IS NULL
UNION ALL
SELECT 'kpi_targets.kpi_id', COUNT(*)
FROM kpi_targets kt LEFT JOIN kpi_master km ON kt.kpi_id = km.kpi_id WHERE km.kpi_id IS NULL
UNION ALL
SELECT 'kpi_targets.unit_id', COUNT(*)
FROM kpi_targets kt LEFT JOIN unit_master u ON kt.unit_id = u.unit_id WHERE kt.unit_id IS NOT NULL AND u.unit_id IS NULL;

-- 9. Duplicate readings for the same tag and timestamp
SELECT tag_id, reading_timestamp, COUNT(*) AS cnt
FROM tag_readings
GROUP BY tag_id, reading_timestamp
HAVING COUNT(*) > 1;

-- 10. Missing source data / tag coverage check
SELECT
  tm.tag_id,
  tm.tag_name,
  COUNT(tr.reading_id) AS reading_count,
  MIN(tr.reading_timestamp) AS first_reading,
  MAX(tr.reading_timestamp) AS last_reading
FROM tag_master tm
LEFT JOIN tag_readings tr ON tm.tag_id = tr.tag_id
GROUP BY tm.tag_id, tm.tag_name
HAVING COUNT(tr.reading_id) = 0
ORDER BY tm.tag_id;
