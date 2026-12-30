-- =============================================================================
-- 10_KPI_TARGETS.sql
-- IOCL Guwahati Refinery EII & Throughput Portal (MySQL 8.0)
-- Source: Energy and Loss report Master 2026.xlsm -> 'Daily E&L report' (STGT/Target)
-- =============================================================================
USE iocl_energy_portal;

INSERT INTO kpi_targets (kpi_id, unit_id, target_value, measurement_unit, effective_from, effective_to)
SELECT k.kpi_id, NULL, 3600, 'MT', '2026-12-01', NULL
FROM kpi_master k
WHERE k.kpi_code = 'CRUDE_TPUT_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_targets kt WHERE kt.kpi_id = k.kpi_id AND kt.unit_id IS NULL AND kt.effective_from = '2026-12-01');

INSERT INTO kpi_targets (kpi_id, unit_id, target_value, measurement_unit, effective_from, effective_to)
SELECT k.kpi_id, NULL, 11.690000, '% on crude', '2026-12-01', NULL
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_AND_LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_targets kt WHERE kt.kpi_id = k.kpi_id AND kt.unit_id IS NULL AND kt.effective_from = '2026-12-01');

INSERT INTO kpi_targets (kpi_id, unit_id, target_value, measurement_unit, effective_from, effective_to)
SELECT k.kpi_id, NULL, 103.900000, '-', '2026-12-01', NULL
FROM kpi_master k
WHERE k.kpi_code = 'MBN'
  AND NOT EXISTS (SELECT 1 FROM kpi_targets kt WHERE kt.kpi_id = k.kpi_id AND kt.unit_id IS NULL AND kt.effective_from = '2026-12-01');

INSERT INTO kpi_targets (kpi_id, unit_id, target_value, measurement_unit, effective_from, effective_to)
SELECT k.kpi_id, NULL, 142.700000, '-', '2026-12-01', NULL
FROM kpi_master k
WHERE k.kpi_code = 'EII'
  AND NOT EXISTS (SELECT 1 FROM kpi_targets kt WHERE kt.kpi_id = k.kpi_id AND kt.unit_id IS NULL AND kt.effective_from = '2026-12-01');

INSERT INTO kpi_targets (kpi_id, unit_id, target_value, measurement_unit, effective_from, effective_to)
SELECT k.kpi_id, NULL, 100, '%', '2026-12-01', NULL
FROM kpi_master k
WHERE k.kpi_code = 'OA'
  AND NOT EXISTS (SELECT 1 FROM kpi_targets kt WHERE kt.kpi_id = k.kpi_id AND kt.unit_id IS NULL AND kt.effective_from = '2026-12-01');

INSERT INTO kpi_targets (kpi_id, unit_id, target_value, measurement_unit, effective_from, effective_to)
SELECT k.kpi_id, NULL, 47, 'kg/h', '2026-12-01', NULL
FROM kpi_master k
WHERE k.kpi_code = 'FLARE_LOSS_KGH'
  AND NOT EXISTS (SELECT 1 FROM kpi_targets kt WHERE kt.kpi_id = k.kpi_id AND kt.unit_id IS NULL AND kt.effective_from = '2026-12-01');

INSERT INTO kpi_targets (kpi_id, unit_id, target_value, measurement_unit, effective_from, effective_to)
SELECT k.kpi_id, NULL, 1.128000, 'MT/day', '2026-12-01', NULL
FROM kpi_master k
WHERE k.kpi_code = 'TOTAL_FLARE_LOSS_MTD'
  AND NOT EXISTS (SELECT 1 FROM kpi_targets kt WHERE kt.kpi_id = k.kpi_id AND kt.unit_id IS NULL AND kt.effective_from = '2026-12-01');

