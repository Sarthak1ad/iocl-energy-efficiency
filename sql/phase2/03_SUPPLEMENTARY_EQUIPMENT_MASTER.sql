-- =============================================================================
-- 03_SUPPLEMENTARY_EQUIPMENT_MASTER.sql
-- Adds 56 deduplicated supplementary equipment records:
--   - 25 linked to MSQU / TPS in unit_master
--   - 31 stored with unit_id = NULL (30 unconfirmed alias parents + 1 MISSING)
-- Prerequisite: run 01_PHASE2_SCHEMA_CHANGES.sql first.
-- =============================================================================
USE iocl_energy_portal;

-- Unconfirmed parent 'DCU' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '03 F-01', 'Furnace', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '03 F-01');

-- Unconfirmed parent 'DCU' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '03- S-14 A/B/C', 'Waste Heat Boiler / Exchanger', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '03- S-14 A/B/C');

-- Unconfirmed parent 'DCU' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '03-F-101', 'Main Fractionator Furnace', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '03-F-101');

-- Unconfirmed parent 'INDSLECT' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '04-E-702', 'CG Splitter Reboiler', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '04-E-702');

-- Unconfirmed parent 'INDSLECT' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '04-E-802', 'Reactor Feed Preheater', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '04-E-802');

-- Unconfirmed parent 'INDSLECT' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '04-E-805', 'H2 Stripper Reboiler', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '04-E-805');

-- Unconfirmed parent 'INDMAX' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '053-V-21', 'Waste Heat Boiler / Exchanger', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '053-V-21');

-- Unconfirmed parent 'INDMAX' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '055-E-05', '3-Cut splitter bottom reboiler', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '055-E-05');

-- Unconfirmed parent 'ISOM' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '056-F-01', 'Naphtha hydrotreater furnace', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '056-F-01');

-- Unconfirmed parent 'NSF-1' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '10 F-001', 'Furnace', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '10 F-001');

-- Unconfirmed parent 'NSF' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '10-F-01', 'Naphtha Splitter Reboiler', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '10-F-01');

-- Unconfirmed parent 'NSF' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '10-F-02', 'Naphtha Splitter Reboiler', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '10-F-02');

-- Unconfirmed parent 'HGU' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '48 F-01', 'Furnace', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '48 F-01');

-- Unconfirmed parent 'HGU' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '48-E-04', 'Waste Heat Boiler / Exchanger', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '48-E-04');

-- Unconfirmed parent 'HGU' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '48-F-01', 'Reformer', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '48-F-01');

-- Unconfirmed parent 'HDT' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '49 F-01', 'Furnace', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '49 F-01');

-- Unconfirmed parent 'HDTU' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '49-F-01', 'Hydro treater Reactor Furnace', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '49-F-01');

-- Unconfirmed parent 'INADEPT-G' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, '57-E-10', 'HPS in feed preheater', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = '57-E-10');

-- Unconfirmed parent 'TPS' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'B-3', 'Boiler', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'B-3');

-- Unconfirmed parent 'TPS' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'B-4', 'Boiler', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'B-4');

-- Unconfirmed parent 'TPS' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'B-5', 'Boiler', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'B-5');

-- Unconfirmed parent 'TPS' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'B-6', 'Boiler', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'B-6');

-- Unconfirmed parent 'TPS' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'B-7', 'Boiler', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'B-7');

-- Unconfirmed parent 'DCU' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'DCU 03 F001', 'Furnace', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'DCU 03 F001');

-- Unconfirmed parent 'NSF' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'E-31', 'LPG Stablizer', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'E-31');

-- Unconfirmed parent 'HDT' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'HDT 49 F-01', 'Furnace', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'HDT 49 F-01');

-- Unconfirmed parent 'HGU' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'HGU 48 F-01', 'Furnace', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'HGU 48 F-01');

-- Unconfirmed parent 'NSF-01' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'NSF-01', 'Furnace', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'NSF-01');

-- Unconfirmed parent 'NSF-02' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'NSF-02', 'Furnace', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'NSF-02');

-- Unconfirmed parent 'DCU' (Alias_Parent_Equipment) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'S-22', 'Absorber Stripper', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'S-22');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '056-E-016 (HPS)', 'ISOM stabilizer reboiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'MSQU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '056-E-016 (HPS)');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '056-E-04', 'NHDT stripper reboiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'MSQU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '056-E-04');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '056-E-15', 'Hydrogenation reactor feed heater,', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'MSQU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '056-E-15');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '056-E-18', 'DIH bottom reboiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'MSQU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '056-E-18');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '056-E-23', 'Caustic recycle heater', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'MSQU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '056-E-23');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '056-E-24', 'Dryer Regenerant vaporizer', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'MSQU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '056-E-24');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, '056-E-52', 'NSU Splitter reboiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'MSQU'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = '056-E-52');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'BOILER 3', 'Boiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'BOILER 3');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'BOILER 3*', 'Boiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'BOILER 3*');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'BOILER 4', 'Boiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'BOILER 4');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'BOILER 4*', 'Boiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'BOILER 4*');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'BOILER 5', 'Boiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'BOILER 5');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'BOILER 6', 'Boiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'BOILER 6');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'BOILER 7', 'Boiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'BOILER 7');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'Boiler-3', 'Boiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'Boiler-3');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'Boiler-4', 'Boiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'Boiler-4');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'Boiler-5', 'Boiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'Boiler-5');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'Boiler-6', 'Boiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'Boiler-6');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'Boiler-7', 'Boiler', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'Boiler-7');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'STG 3', 'Steam Turbine Generator (STG)', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'STG 3');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'STG 4', 'Steam Turbine Generator (STG)', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'STG 4');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'STG 5', 'Steam Turbine Generator (STG)', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'STG 5');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'STG-3', 'Steam Turbine Generator (STG)', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'STG-3');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'STG-4', 'Steam Turbine Generator (STG)', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'STG-4');

INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT u.unit_id, 'STG-5', 'Steam Turbine Generator (STG)', NULL, NULL, 1
FROM unit_master u
WHERE u.unit_code = 'TPS'
  AND NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id = u.unit_id AND e.equipment_name = 'STG-5');

-- Unconfirmed parent 'MISSING' (Pending_Utility_Or_Missing) -> unit_id = NULL
INSERT INTO equipment_master (unit_id, equipment_name, equipment_type, rated_capacity, capacity_unit, is_active)
SELECT NULL, 'Tank-1', 'Fuel Oil Tank', NULL, NULL, 1
WHERE NOT EXISTS (SELECT 1 FROM equipment_master e WHERE e.unit_id IS NULL AND e.equipment_name = 'Tank-1');

