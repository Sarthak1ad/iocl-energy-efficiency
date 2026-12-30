-- =============================================================================
-- 08_ENERGY_CONSUMPTION.sql
-- IOCL Guwahati Refinery EII & Throughput Portal (MySQL 8.0)
-- Source: Energy and Loss report Master 2026.xlsm -> 'Daily E&L report' (2026-12-07)
-- Note: energy_value is left NULL (calculated downstream in Python).
-- =============================================================================
USE iocl_energy_portal;

INSERT INTO energy_consumption (unit_id, record_date, energy_source, quantity, measurement_unit, calorific_value, energy_value, energy_unit, data_source)
SELECT NULL, '2026-12-07', 'IFO (Fuel Oil)', 88.417805, 'MT', 9800, NULL, NULL, 'Daily E&L report!C35,L7'
WHERE NOT EXISTS (SELECT 1 FROM energy_consumption ec WHERE ec.unit_id IS NULL AND ec.record_date = '2026-12-07' AND ec.energy_source = 'IFO (Fuel Oil)');

INSERT INTO energy_consumption (unit_id, record_date, energy_source, quantity, measurement_unit, calorific_value, energy_value, energy_unit, data_source)
SELECT NULL, '2026-12-07', 'RFG (Fuel Gas)', 124.424635, 'MT', 10800, NULL, NULL, 'Daily E&L report!C36,L8'
WHERE NOT EXISTS (SELECT 1 FROM energy_consumption ec WHERE ec.unit_id IS NULL AND ec.record_date = '2026-12-07' AND ec.energy_source = 'RFG (Fuel Gas)');

INSERT INTO energy_consumption (unit_id, record_date, energy_source, quantity, measurement_unit, calorific_value, energy_value, energy_unit, data_source)
SELECT NULL, '2026-12-07', 'LN HGU (Naphtha HGU)', 5.987950, 'MT', 10500, NULL, NULL, 'Daily E&L report!C37,L9'
WHERE NOT EXISTS (SELECT 1 FROM energy_consumption ec WHERE ec.unit_id IS NULL AND ec.record_date = '2026-12-07' AND ec.energy_source = 'LN HGU (Naphtha HGU)');

INSERT INTO energy_consumption (unit_id, record_date, energy_source, quantity, measurement_unit, calorific_value, energy_value, energy_unit, data_source)
SELECT NULL, '2026-12-07', 'Purge Gas', 65.196180, 'MT', 3600, NULL, NULL, 'Daily E&L report!C38,L10'
WHERE NOT EXISTS (SELECT 1 FROM energy_consumption ec WHERE ec.unit_id IS NULL AND ec.record_date = '2026-12-07' AND ec.energy_source = 'Purge Gas');

INSERT INTO energy_consumption (unit_id, record_date, energy_source, quantity, measurement_unit, calorific_value, energy_value, energy_unit, data_source)
SELECT NULL, '2026-12-07', 'IND Coke (Coke Indmax)', 26.160000, 'MT', 9500, NULL, NULL, 'Daily E&L report!C39,L11'
WHERE NOT EXISTS (SELECT 1 FROM energy_consumption ec WHERE ec.unit_id IS NULL AND ec.record_date = '2026-12-07' AND ec.energy_source = 'IND Coke (Coke Indmax)');

INSERT INTO energy_consumption (unit_id, record_date, energy_source, quantity, measurement_unit, calorific_value, energy_value, energy_unit, data_source)
SELECT NULL, '2026-12-07', 'NG (Natural Gas - HGU)', 6.815970, 'MT', 11700, NULL, NULL, 'Daily E&L report!C40,L12'
WHERE NOT EXISTS (SELECT 1 FROM energy_consumption ec WHERE ec.unit_id IS NULL AND ec.record_date = '2026-12-07' AND ec.energy_source = 'NG (Natural Gas - HGU)');

