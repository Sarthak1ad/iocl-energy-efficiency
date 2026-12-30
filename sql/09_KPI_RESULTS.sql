-- =============================================================================
-- 09_KPI_RESULTS.sql
-- IOCL Guwahati Refinery EII & Throughput Portal (MySQL 8.0)
-- Source: Energy and Loss report Master 2026.xlsm
--   ('Day Wise T\'put, MBN, FL, EII', 'Cumm MBNEII', 'Daily E&L report')
-- =============================================================================
USE iocl_energy_portal;

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-06', 3615, 'MT', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'CRUDE_TPUT_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-06');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-06', 317.002539, 'MT', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-06');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-06', 1.997980, '% on crude', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-06');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-06', 8.824357, '% on crude', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_AND_LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-06');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-06', 76.404791, '-', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'MBN'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-06');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-06', 96.270037, '-', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'EII'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-06');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-18', 3679, 'MT', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'CRUDE_TPUT_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-18');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-18', 370.886229, 'MT', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-18');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-18', 2.320280, '% on crude', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-18');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-18', 10.144238, '% on crude', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_AND_LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-18');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-18', 100.757964, '-', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'MBN'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-18');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-18', 136.023252, '-', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'EII'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-18');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-19', 3620, 'MT', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'CRUDE_TPUT_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-19');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-19', 366.873594, 'MT', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-19');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-19', 2.886610, '% on crude', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-19');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-19', 10.214370, '% on crude', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_AND_LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-19');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-19', 101.455475, '-', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'MBN'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-19');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-19', 136.964891, '-', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'EII'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-19');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-20', 3620, 'MT', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'CRUDE_TPUT_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-20');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-20', 360.853163, 'MT', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-20');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-20', 4.577180, '% on crude', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-20');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-20', 10.094761, '% on crude', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_AND_LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-20');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-20', 100.267517, '-', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'MBN'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-20');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2025-05-20', 135.361148, '-', 'VERIFIED_SOURCE', 'Day Wise T\'put, MBN, FL, EII'
FROM kpi_master k
WHERE k.kpi_code = 'EII'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2025-05-20');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-01', 3606, 'MT', 'VERIFIED_SOURCE', 'Cumm MBNEII'
FROM kpi_master k
WHERE k.kpi_code = 'CRUDE_TPUT_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-01');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-01', 316.300000, 'MT', 'VERIFIED_SOURCE', 'Cumm MBNEII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_AND_LOSS_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-01');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-01', 8.771492, '% on crude', 'VERIFIED_SOURCE', 'Cumm MBNEII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_AND_LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-01');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-02', 3612, 'MT', 'VERIFIED_SOURCE', 'Cumm MBNEII'
FROM kpi_master k
WHERE k.kpi_code = 'CRUDE_TPUT_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-02');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-02', 320.600000, 'MT', 'VERIFIED_SOURCE', 'Cumm MBNEII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_AND_LOSS_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-02');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-02', 8.875969, '% on crude', 'VERIFIED_SOURCE', 'Cumm MBNEII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_AND_LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-02');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-06', 319, 'MT', 'VERIFIED_SOURCE', 'Cumm MBNEII'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_AND_LOSS_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-06');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 3615, 'MT', 'VERIFIED_SOURCE', 'Daily E&L report!E6'
FROM kpi_master k
WHERE k.kpi_code = 'CRUDE_TPUT_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 317.002539, 'MT', 'VERIFIED_SOURCE', 'Daily E&L report!E7'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 8.769088, '% on crude', 'VERIFIED_SOURCE', 'Daily E&L report!E8'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 0.055269, '% on crude', 'VERIFIED_SOURCE', 'Daily E&L report!E9'
FROM kpi_master k
WHERE k.kpi_code = 'LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 319.000519, 'MT', 'VERIFIED_SOURCE', 'Daily E&L report!E10'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_AND_LOSS_MT'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 8.824357, '% on crude', 'VERIFIED_SOURCE', 'Daily E&L report!E11'
FROM kpi_master k
WHERE k.kpi_code = 'FUEL_AND_LOSS_PCT_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 76.404791, '-', 'VERIFIED_SOURCE', 'Daily E&L report!E12'
FROM kpi_master k
WHERE k.kpi_code = 'MBN'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 76.237777, '-', 'VERIFIED_SOURCE', 'Daily E&L report!F12'
FROM kpi_master k
WHERE k.kpi_code = 'CUMM_MBN'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 96.270037, '-', 'VERIFIED_SOURCE', 'Daily E&L report!E13'
FROM kpi_master k
WHERE k.kpi_code = 'EII'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 96.059599, '-', 'VERIFIED_SOURCE', 'Daily E&L report!F13'
FROM kpi_master k
WHERE k.kpi_code = 'CUMM_EII'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 100, '%', 'VERIFIED_SOURCE', 'Daily E&L report!E14'
FROM kpi_master k
WHERE k.kpi_code = 'OA'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 83.249167, 'kg/h', 'VERIFIED_SOURCE', 'Daily E&L report!E19'
FROM kpi_master k
WHERE k.kpi_code = 'FLARE_LOSS_KGH'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 1.997980, 'MT/day', 'VERIFIED_SOURCE', 'Daily E&L report!E20'
FROM kpi_master k
WHERE k.kpi_code = 'TOTAL_FLARE_LOSS_MTD'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 44917.965000, 'INR/day', 'VERIFIED_SOURCE', 'Daily E&L report!E21'
FROM kpi_master k
WHERE k.kpi_code = 'FLARE_MONETARY_LOSS'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

INSERT INTO kpi_results (kpi_id, unit_id, result_date, kpi_value, measurement_unit, calculation_status, remarks)
SELECT k.kpi_id, NULL, '2026-12-07', 3.452870, '% on crude', 'VERIFIED_SOURCE', 'Daily E&L report!D47'
FROM kpi_master k
WHERE k.kpi_code = 'TPS_FUEL_ON_CRUDE'
  AND NOT EXISTS (SELECT 1 FROM kpi_results kr WHERE kr.kpi_id = k.kpi_id AND kr.unit_id IS NULL AND kr.result_date = '2026-12-07');

