-- =============================================================================
-- 11_SCHEMA_NULLABILITY_CHANGES.sql
-- IOCL Guwahati Refinery EII & Throughput Portal (MySQL 8.0)
--
-- ASSESSMENT RESULT: NO MANDATORY NULLABILITY CHANGES ARE REQUIRED.
--   Verified against SHOW CREATE TABLE for all 10 tables:
--   - tag_master:           unit_id, equipment_id, parameter_id already allow NULL.
--   - operational_readings: parameter_id, unit_id already allow NULL.
--   - energy_consumption:   unit_id already allows NULL.
--   - kpi_results:          unit_id already allows NULL.
--   - kpi_targets:          unit_id already allows NULL.
--
-- OPTIONAL NON-DESTRUCTIVE RECOMMENDATIONS (commented out; require supervisor approval):
-- 1. If 'GWA.03fi029.pv' and 'GWA.03FI029.PV' must be stored as 2 distinct rows,
--    change tag_name collation to case-sensitive utf8mb4_0900_as_cs.
--    (Not recommended right now because PHD_Tag_Values_EII_TAGS_10Minutes.xlsx
--     shows both columns carry 100% identical values across all 11,544 timestamps.)
--
--    ALTER TABLE tag_master
--      MODIFY COLUMN tag_name VARCHAR(150) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs NOT NULL;
--
-- 2. Prevent duplicate equipment names within the same unit:
--    ALTER TABLE equipment_master
--      ADD UNIQUE KEY uq_unit_equipment (unit_id, equipment_name);
-- =============================================================================
USE iocl_energy_portal;

SELECT 'No mandatory NULLability schema changes required.' AS status;
