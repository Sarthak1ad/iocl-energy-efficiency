-- =============================================================================
-- 02_EQUIPMENT_MASTER.sql
-- IOCL Guwahati Refinery EII & Throughput Portal (MySQL 8.0)
-- Safe, idempotent insert for 10 verified equipment records.
-- Uses WHERE NOT EXISTS because equipment_master has no UNIQUE key on (unit_id, equipment_name).
-- =============================================================================
USE iocl_energy_portal;

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '01-C-1A', 'Main Fractionator Furnace', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'CDU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '01-C-1A');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '10 F-002', 'Furnace', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'NSF_2'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '10 F-002');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '50-E-04', 'MPS to SWS bottom reboiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'SRU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '50-E-04');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '51A-E-01', 'Waste Heat Boiler / Exchanger', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'SRU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '51A-E-01');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '51A-E-02/03/04', 'Waste Heat Boiler / Exchanger', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'SRU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '51A-E-02/03/04');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '51B-E-02', 'MPS to ARU reboiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'SRU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '51B-E-02');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '56 F-01', 'Furnace', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'NHDT'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '56 F-01');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'C1A', 'Furnace', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'CDU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'C1A');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'CDU C1A ', 'Furnace', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'CDU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'CDU C1A ');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'NHDT 56 F-01', 'Furnace', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'NHDT'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'NHDT 56 F-01');

