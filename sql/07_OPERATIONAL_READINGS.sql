-- =============================================================================
-- 07_OPERATIONAL_READINGS.sql
-- IOCL Guwahati Refinery EII & Throughput Portal (MySQL 8.0)
-- Source: Energy and Loss report Master 2026.xlsm -> 'Daily E&L report' (2026-12-07)
-- =============================================================================
USE iocl_energy_portal;

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 0.055269, '% on crude', 'Daily E&L report', 'Daily E&L report!E9'
FROM parameter_master p
WHERE p.parameter_code = 'ENERGY_PARAMETERS_LOSS'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 6.856230, 'MT/day', 'Daily E&L report', 'Daily E&L report!E24'
FROM parameter_master p
WHERE p.parameter_code = 'FGRS_RECOVERY'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 11.972917, 'g/mol', 'Daily E&L report', 'Daily E&L report!E25'
FROM parameter_master p
WHERE p.parameter_code = 'FLARE_GAS_MOL_WT'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 0.174480, 'MT/day', 'Daily E&L report', 'Daily E&L report!E26'
FROM parameter_master p
WHERE p.parameter_code = 'LPG_MAKE_UP'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 74.528659, 'MT/day', 'Daily E&L report', 'Daily E&L report!D29'
FROM parameter_master p
WHERE p.parameter_code = 'NG_AS_HGU_FEED'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 2.500000, 'MT/day', 'Daily E&L report', 'Daily E&L report!D30'
FROM parameter_master p
WHERE p.parameter_code = 'NG_MAKE_UP_TO_RFG'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 6.813149, 'MT/day', 'Daily E&L report', 'Daily E&L report!D31'
FROM parameter_master p
WHERE p.parameter_code = 'NG_AS_HGU_FUEL'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 83.841808, 'MT/day', 'Daily E&L report', 'Daily E&L report!D32'
FROM parameter_master p
WHERE p.parameter_code = 'NG_TOTAL'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 88.417805, 'MT', 'Daily E&L report', 'Daily E&L report!C35'
FROM parameter_master p
WHERE p.parameter_code = 'IFO_MT_2'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 124.424635, 'MT', 'Daily E&L report', 'Daily E&L report!C36'
FROM parameter_master p
WHERE p.parameter_code = 'RFG_MT'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 5.987950, 'MT', 'Daily E&L report', 'Daily E&L report!C37'
FROM parameter_master p
WHERE p.parameter_code = 'LN_HGU_MT'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 65.196180, 'MT', 'Daily E&L report', 'Daily E&L report!C38'
FROM parameter_master p
WHERE p.parameter_code = 'PURGE_GAS_MT_2'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 26.160000, 'MT', 'Daily E&L report', 'Daily E&L report!C39'
FROM parameter_master p
WHERE p.parameter_code = 'IND_COKE_MT_2'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

INSERT INTO operational_readings (parameter_id, unit_id, reading_timestamp, reading_value, measurement_unit, source, remarks)
SELECT p.parameter_id, NULL, '2026-12-07 07:00:00', 9.891667, 'MW', 'Daily E&L report', 'Daily E&L report!D46 (Average)'
FROM parameter_master p
WHERE p.parameter_code = '132_KV_GRID_POWER'
  AND NOT EXISTS (SELECT 1 FROM operational_readings o WHERE o.parameter_id = p.parameter_id AND o.unit_id IS NULL AND o.reading_timestamp = '2026-12-07 07:00:00');

