-- =============================================================================
-- 05_TAG_MASTER.sql
-- IOCL Guwahati Refinery EII & Throughput Portal (MySQL 8.0)
-- Authoritative 200 tags from PHD_Tags_Only_Single_Column-v2.xlsx
--
-- IMPACT NOTE ON EXISTING RECORDS:
--   tag_master currently holds 199 rows with NULL unit_id/equipment_id/parameter_id
--   and verification_status = 'Pending_Verification'.
--   ON DUPLICATE KEY UPDATE uses COALESCE(VALUES(...), existing) to enrich
--   verified unit/equipment/parameter/description/source_sheet without
--   overwriting non-NULL mappings, and updates tag_type & verification_status.
--
-- CASE COLLISION NOTE (200 source tags -> 199 unique DB rows):
--   Row 97: 'GWA.03fi029.pv' and Row 98: 'GWA.03FI029.PV' collide under
--   MySQL utf8mb4_0900_ai_ci UNIQUE KEY(tag_name). Row 98 is commented out
--   below (identical 11,543 values confirmed in PHD_Tag_Values_EII_TAGS_10Minutes.xlsx).
-- =============================================================================
USE iocl_energy_portal;

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056AI5202', 'CONFLICT: Excess O2 | Excess O2 – NHDT 56 F-01', (SELECT unit_id FROM unit_master WHERE unit_code = 'NHDT' LIMIT 1), NULL, NULL, 'PHD', 'Furnace tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FI0507', 'NHDT', (SELECT unit_id FROM unit_master WHERE unit_code = 'NHDT' LIMIT 1), NULL, NULL, 'PHD', 'Hydrogen balance', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FI0704', 'Fresh Feed', (SELECT unit_id FROM unit_master WHERE unit_code = 'BENSAT_REACTOR' LIMIT 1), NULL, NULL, 'PHD', 'T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('(056FI0704+056FIC0701PV)', NULL, NULL, NULL, NULL, 'Calculated_Expression', NULL, 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FI1001', 'ISOM', NULL, NULL, NULL, 'PHD', 'Hydrogen balance', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FI1205', 'ISOM', NULL, NULL, NULL, 'PHD', 'Hydrogen balance', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FI3302', 'MSQ (NSU+NHT+ISOM+DIP)', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FI3305', 'MSQ (NSU+NHT+ISOM+DIP)', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056fi3404', 'ISOM', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FI3802', 'CONFLICT: FG to ISOM | FG to ISOM (duplicate of Z)', NULL, NULL, NULL, 'PHD', 'Fuel Analysis | Fuel and Flare tags, Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FI4001', 'CONFLICT: Inst air MSQ | MSQ', NULL, NULL, NULL, 'PHD', 'Air tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FI9303', 'MSQ (NSU+NHT+ISOM+DIP)', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FIC0103PV', 'Fresh Feed', (SELECT unit_id FROM unit_master WHERE unit_code = 'NHDT' LIMIT 1), NULL, NULL, 'PHD', 'T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FIC0202PV', 'NHDT', (SELECT unit_id FROM unit_master WHERE unit_code = 'NHDT' LIMIT 1), NULL, NULL, 'PHD', 'Hydrogen balance', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FIC1201PV', 'CONFLICT: DIH  Feed | DIH Feed', (SELECT unit_id FROM unit_master WHERE unit_code = 'DIH' LIMIT 1), NULL, NULL, 'PHD', 'T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FIC5102PV', 'Feed to NSU', (SELECT unit_id FROM unit_master WHERE unit_code = 'NSU' LIMIT 1), NULL, NULL, 'PHD', 'T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056FIC9201.PV', 'Feed to DIP', (SELECT unit_id FROM unit_master WHERE unit_code = 'DIP' LIMIT 1), NULL, NULL, 'PHD', 'T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056PIC5210.PV', 'CONFLICT: Furnace/Boiler Draft | NHDT 56 F-01 – Furnace Draft', (SELECT unit_id FROM unit_master WHERE unit_code = 'NHDT' LIMIT 1), (SELECT equipment_id FROM equipment_master WHERE equipment_name = 'NHDT 56 F-01' LIMIT 1), NULL, 'PHD', 'FURNACE DRAFT', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056TI0303', 'CONFLICT: Pre-heat – NHDT 56 F-01 | Preheat temp', (SELECT unit_id FROM unit_master WHERE unit_code = 'NHDT' LIMIT 1), NULL, NULL, 'PHD', 'Furnace tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('056TI5203', 'CONFLICT: Stack temp | Stack temp – NHDT 56 F-01', (SELECT unit_id FROM unit_master WHERE unit_code = 'NHDT' LIMIT 1), NULL, NULL, 'PHD', 'Furnace tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('057FT1202', 'Fresh Feed', (SELECT unit_id FROM unit_master WHERE unit_code = 'INDADEPTG' LIMIT 1), NULL, NULL, 'PHD', 'T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('057ft1304', 'CONFLICT: HPS in feed preheater | IndadeptG', NULL, NULL, NULL, 'PHD', 'RECOVERABLE CONDENSATE, RECOVERABLE CONDENSATE | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('057FT1801A', 'Indadept G', NULL, NULL, NULL, 'PHD', 'Hydrogen balance', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('057FT1801B', 'Indadept G', NULL, NULL, NULL, 'PHD', 'Hydrogen balance', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('057FT2701A', 'Activation', NULL, NULL, NULL, 'PHD', 'Hydrogen balance', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('057FT2701B', 'Activation', NULL, NULL, NULL, 'PHD', 'Hydrogen balance', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('057FT5103', 'CONFLICT: INDADeptG | Inst air INDADeptG', NULL, NULL, NULL, 'PHD', 'Air tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('057FT5601', 'IndadeptG', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('057FT5602', 'IndadeptG', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-AT-510', 'CONFLICT: Boiler-5 – Excess Oxygen | Excess O2', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-AT-610', 'CONFLICT: Boiler-6 – Excess Oxygen | Excess O2', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-AT-710', 'CONFLICT: Boiler-7 – Excess Oxygen | Excess O2', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-DIC-4_1', 'CONFLICT: BLR5 – Furnace Draft | Furnace/Boiler Draft', NULL, NULL, NULL, 'PHD', 'FURNACE DRAFT', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FI-1', 'CONFLICT: Boiler-5 – Steam Load | Boiler-5 | HP Boiler-5 | Steam load', NULL, NULL, NULL, 'PHD', 'Boilers Tag, Boilers Tag | STEAm TAGS BL, STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FI-2', 'CONFLICT: BFW flow | Boiler-5 – Feed Water Flow', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FI-5A', 'CONFLICT: Fuel Oil | IFO – Boiler-5 | Boiler-5 – Fuel Oil', NULL, NULL, NULL, 'PHD', 'Boilers Tag, Fuel Analysis | Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FI-603', 'CONFLICT: Fuel Oil | IFO – Boiler-6 | Boiler-6 – Fuel Oil', NULL, NULL, NULL, 'PHD', 'Boilers Tag, Fuel Analysis | Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FI-604', 'CONFLICT: Fuel gas | GAS – Boiler-6 | Boiler-6 – Fuel Gas', NULL, NULL, NULL, 'PHD', 'Boilers Tag, Fuel Analysis | Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FT-006', 'CONFLICT: De-aerator Steam Flow | TPS AUXILIARY | Deaerator steam flow | MP TPS AUXILIARY', NULL, NULL, NULL, 'PHD', 'Boilers Tag, Boilers Tag | STEAm TAGS BL, STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FT-1102', 'CONFLICT: HP HP TO MP PRDS | MP HP TO MP PRDS | PRDS HPS to MPS | PRDS HPS to MPS | HP TO MP PRDS', NULL, NULL, NULL, 'PHD', 'Boilers Tag, Boilers Tag | STEAm TAGS BL, STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FT-17', 'CONFLICT: LP OM&S | LPS to OM&S / PRDS MP-LP | LPS to OM&S / PRDS MPS to LPS | OM&S', NULL, NULL, NULL, 'PHD', 'Boilers Tag, Boilers Tag | RECOVERABLE CONDENSATE | STEAm TAGS BL, STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FT-601', 'CONFLICT: Boiler-6 – Steam Load | Boiler-6 | HP Boiler-6 | Steam load', NULL, NULL, NULL, 'PHD', 'Boilers Tag, Boilers Tag | STEAm TAGS BL, STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FT-602', 'CONFLICT: BFW flow | Boiler-6 – Feed Water Flow', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FT-701', 'CONFLICT: Boiler-7 – Steam Load | Boiler-7 | HP Boiler-7 | Steam load', NULL, NULL, NULL, 'PHD', 'Boilers Tag, Boilers Tag | STEAm TAGS BL, STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FT-702', 'CONFLICT: BFW flow | Boiler-7 – Feed Water Flow', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FT-703', 'CONFLICT: Fuel Oil | IFO – Boiler-7 | Boiler-7 – Fuel Oil', NULL, NULL, NULL, 'PHD', 'Boilers Tag, Fuel Analysis | Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-FT-704', 'CONFLICT: Fuel gas | GAS – Boiler-7 | Boiler-7 – Fuel Gas', NULL, NULL, NULL, 'PHD', 'Boilers Tag, Fuel Analysis | Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-PI-1A', 'CONFLICT: Boiler-5 – Main Steam Pressure | Main steam press', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-PI-610C', NULL, NULL, NULL, NULL, 'PHD', NULL, 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-PI-610B', NULL, NULL, NULL, NULL, 'PHD', NULL, 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-PI-610A', NULL, NULL, NULL, NULL, 'PHD', NULL, 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-PT-601B', 'CONFLICT: Boiler-6 – Main Steam Pressure | Main steam press', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-PT-701B', 'CONFLICT: Boiler-7 – Main Steam Pressure | Main steam press', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-PT-710C', NULL, NULL, NULL, NULL, 'PHD', NULL, 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-PT-710B', NULL, NULL, NULL, NULL, 'PHD', NULL, 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-PT-710A', NULL, NULL, NULL, NULL, 'PHD', NULL, 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-TE-002', 'CONFLICT: Deaerator-4 Outlet Temperature | Deaerator-4 outlet temp', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-TE-014', 'CONFLICT: DM Water Temperature – Ex S2C/D | DMW temp ex S2C/D', NULL, NULL, NULL, 'PHD', 'Boilers Tag, Boilers Tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-TE-1', 'CONFLICT: Boiler-5 – Main Steam Temperature | Main steam temp', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-TE-10', 'CONFLICT: Boiler-5 – Stack Temperature | Stack temp', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-TE-601C', 'CONFLICT: Boiler-6 – Main Steam Temperature | Main steam temp', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-TE-610E', 'CONFLICT: Boiler-6 – Stack Temperature | Stack temp', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-TE-710E', 'CONFLICT: Boiler-7 – Stack Temperature | Stack temp', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('11-TT-701B', 'CONFLICT: Boiler-7 – Main Steam Temperature | Main steam temp', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.00FI_3001.PV', 'CONFLICT: Inst air SRU | SRU', NULL, NULL, NULL, 'PHD', 'Air tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.00FI_3501.PV', 'SRU', (SELECT unit_id FROM unit_master WHERE unit_code = 'SRU' LIMIT 1), NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.00FI_3701.PV', 'SRU', (SELECT unit_id FROM unit_master WHERE unit_code = 'SRU' LIMIT 1), NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.00FI_5003.PV', 'CONFLICT: LPG Make-up | LPG make-up | LPG', NULL, NULL, NULL, 'PHD', 'Daily E&L report | Fuel Analysis | Fuel and Flare tags, Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.00FT-0604.PV', 'CONFLICT: NG make-up to RFG | RFG make-up', NULL, NULL, NULL, 'PHD', 'Daily E&L report | NG Tags, NG Tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.00FY_3901.PV', 'CONFLICT: HP to Reboilers (E-05,6 &7) | SRU', NULL, NULL, NULL, 'PHD', 'RECOVERABLE CONDENSATE, RECOVERABLE CONDENSATE | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.00PC_5002.OP', 'LPG Vap C/v opening', NULL, NULL, NULL, 'PHD', 'Daily E&L report', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.00PC_5005.OP', 'NA', NULL, NULL, NULL, 'PHD', 'Daily E&L report', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.00PC_5005A.OP', 'CONFLICT: Opening of RFG vent valve to flare | RGF to Vent | RFG to Vent valve opening', NULL, NULL, NULL, 'PHD', 'Daily E&L report | RHQ ENCON DOR | GR ENCON DOR | Fuel and Flare tags | Sheet3, Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01AI001.PV', 'CONFLICT: Excess O2 | Excess O2 – CDU C1A', (SELECT unit_id FROM unit_master WHERE unit_code = 'CDU' LIMIT 1), (SELECT equipment_id FROM equipment_master WHERE equipment_name = 'CDU C1A ' LIMIT 1), NULL, 'PHD', 'Furnace tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01FI070.PV', 'CDU+NSF', (SELECT unit_id FROM unit_master WHERE unit_code = 'CDU' LIMIT 1), NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01FI1213A.PV', 'CDU IFO return', (SELECT unit_id FROM unit_master WHERE unit_code = 'CDU' LIMIT 1), NULL, NULL, 'PHD', 'Fuel and Flare tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01FI1214A.PV', 'CDU IFO supply', (SELECT unit_id FROM unit_master WHERE unit_code = 'CDU' LIMIT 1), NULL, NULL, 'PHD', 'Fuel and Flare tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01FI1214A.PV-GWA.01FI1213A.PV', 'IFO – CDU', (SELECT unit_id FROM unit_master WHERE unit_code = 'CDU' LIMIT 1), NULL, NULL, 'PHD', 'Fuel Analysis', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01FI1216.PV', 'CONFLICT: FG to CDU | GAS – CDU | FG TO CDU', (SELECT unit_id FROM unit_master WHERE unit_code = 'CDU' LIMIT 1), NULL, NULL, 'PHD', 'Fuel Analysis | Fuel and Flare tags, Fuel and Flare tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01FI504.PV', 'CONFLICT: CDU | Inst air CDU', NULL, NULL, NULL, 'PHD', 'Air tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01FIC101.PV', 'Total cond/stripped to Desalter', (SELECT unit_id FROM unit_master WHERE unit_code = 'CDU' LIMIT 1), NULL, NULL, 'PHD', 'Boilers Tag', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01fic101.pv-GWA.01fic130.pv', 'Condensate to Desalter', NULL, NULL, NULL, 'PHD', 'CRS RECOVERY', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01fic130.pv', 'Stripped Water to Desalter', NULL, NULL, NULL, 'PHD', 'CRS RECOVERY', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01FIC2027N.PV', 'Crude+ Slop', (SELECT unit_id FROM unit_master WHERE unit_code = 'CDU' LIMIT 1), NULL, NULL, 'PHD', 'Fuel Analysis | T\'puts, T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01HIC2054A.OP', 'Damper opening', NULL, (SELECT equipment_id FROM equipment_master WHERE equipment_name = 'CDU C1A ' LIMIT 1), NULL, 'PHD', 'vent & damper bypass', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01PIC2058.PV', 'CONFLICT: CDU C1A – Furnace Draft | Furnace/Boiler Draft', (SELECT unit_id FROM unit_master WHERE unit_code = 'CDU' LIMIT 1), (SELECT equipment_id FROM equipment_master WHERE equipment_name = 'CDU C1A ' LIMIT 1), NULL, 'PHD', 'FURNACE DRAFT', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01TAH1509.PV', 'CONFLICT: Stack temp | Stack temp – CDU C1A', (SELECT unit_id FROM unit_master WHERE unit_code = 'CDU' LIMIT 1), (SELECT equipment_id FROM equipment_master WHERE equipment_name = 'CDU C1A ' LIMIT 1), NULL, 'PHD', 'Furnace tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01TI1201.PV', 'CONFLICT: CDU preheat temp (unlabeled here) | Pre-heat – CDU C1A | Preheat temp', (SELECT unit_id FROM unit_master WHERE unit_code = 'CDU' LIMIT 1), NULL, NULL, 'PHD', 'Boilers Tag, Boilers Tag | Furnace tags, Furnace tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01TI1502.PV', 'CONFLICT: Comb air temp | Combustion air temp. – CDU C1A', (SELECT unit_id FROM unit_master WHERE unit_code = 'CDU' LIMIT 1), (SELECT equipment_id FROM equipment_master WHERE equipment_name = 'CDU C1A ' LIMIT 1), NULL, 'PHD', 'Furnace tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01TI3022.PV', 'CONFLICT: Misc CDU temp (unlabeled) | NA', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.01TIC2046A.OP', 'CONFLICT: APH bypass | APH bypass opening', NULL, (SELECT equipment_id FROM equipment_master WHERE equipment_name = 'CDU C1A ' LIMIT 1), NULL, 'PHD', 'vent & damper bypass', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03AI604A1.PV', 'CONFLICT: Excess O2 A1 | Excess O2 – DCU 03 F001', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03AI604A2.PV', 'CONFLICT: Excess O2 A2 | Excess O2 – DCU 03 F001', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03AI604B1.PV', 'CONFLICT: Excess O2 B1 | Excess O2 – DCU 03 F001', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03AI604B2.PV', 'CONFLICT: Excess O2 B2 | Excess O2 – DCU 03 F001', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('(GWA.03FI014N.PV+GWA.03FI054.PV)', NULL, NULL, NULL, NULL, 'Calculated_Expression', NULL, 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03fi029.pv', 'Cond to DCU steam gen (E-01)', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

-- [ROW 98] SKIPPED (case collision with row 97 under utf8mb4_0900_ai_ci): GWA.03FI029.PV
INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03FI042.PV', 'CONFLICT: DCU | MP DCU', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03FI066.PV', 'CONFLICT: DCU | Inst air DCU', NULL, NULL, NULL, 'PHD', 'Air tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03FI105.PV', 'CONFLICT: FG TO DCU | FG to DCU', NULL, NULL, NULL, 'PHD', 'Fuel Analysis | Fuel and Flare tags, Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03FI701.PV', 'CONFLICT: DCU IFO return | DCU IFO return (hdr X16 wrong!)', NULL, NULL, NULL, 'PHD', 'Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03FI703.PV', 'DCU IFO supply', NULL, NULL, NULL, 'PHD', 'Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03FI703.PV-GWA.03FI701.PV', 'IFO – DCU', NULL, NULL, NULL, 'PHD', 'Fuel Analysis', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03FIC023.pv', 'CONFLICT: To DCU  CL-02 OVHD Wash Water | To DCU CL-02 OVHD Wash Water', NULL, NULL, NULL, 'PHD', 'CRS RECOVERY', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03HIC604.OP', 'Damper opening', NULL, NULL, NULL, 'PHD', 'vent & damper bypass', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03PIC605.PV', 'CONFLICT: DCU 03 F001 – Furnace Draft | Furnace/Boiler Draft', NULL, NULL, NULL, 'PHD', 'FURNACE DRAFT', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03TI130.PV', 'CONFLICT: Pre-heat – DCU 03 F001 | Preheat temp', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03TI607_A1.PV', 'CONFLICT: Comb air temp A1 | Combustion air temp. – DCU 03 F001 (Individual passes)', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03TI607_A2.PV', 'CONFLICT: Comb air temp A2 | Combustion air temp. – DCU 03 F001 (Individual passes)', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03TI607_B1.PV', 'CONFLICT: Comb air temp B1 | Combustion air temp. – DCU 03 F001 (Individual passes)', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03TI607_B2.PV', 'CONFLICT: Comb air temp B2 | Combustion air temp. – DCU 03 F001 (Individual passes)', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03TI620A.PV', 'CONFLICT: Stack temp | Stack temp – DCU 03 F001', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03TI803A.PV', 'Comb air temp', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03TIC806.OP', 'CONFLICT: APH bypass | APH bypass opening', NULL, NULL, NULL, 'PHD', 'vent & damper bypass', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.03TIC806.PV', 'Stack temp – DCU 03 F001', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.04FT1101.PV', 'Feed to CG Splitter', (SELECT unit_id FROM unit_master WHERE unit_code = 'CG_SPLITTER' LIMIT 1), NULL, NULL, 'PHD', 'T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.04FT5202.PV', 'INDSLECT', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.04FT5203.PV', 'INDSLECT', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.04FT5204.PV', 'INDSLECT', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.04FT8201B.PV', 'Fresh Feed', (SELECT unit_id FROM unit_master WHERE unit_code = 'INDSLECT_G' LIMIT 1), NULL, NULL, 'PHD', 'T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.04FT8601.PV', 'IndselectG', NULL, NULL, NULL, 'PHD', 'Hydrogen balance', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.07FI02.PV', 'CONFLICT: Flare Gas Processed | Fuel Analysis row 24 (FGRS Recovery)', NULL, NULL, NULL, 'PHD', 'Fuel Analysis, Fuel Analysis | Fuel and Flare tags | T\'puts, T\'puts', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('(GWA.07FI02.PV*GWA.07MW04.PV / 22.4)', NULL, NULL, NULL, NULL, 'Calculated_Expression', NULL, 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.07FI04.PV', 'CONFLICT: Flare flow | Flare flow | Flare Gas Flow | Main flare flow', NULL, NULL, NULL, 'PHD', 'Daily E&L report | Fuel Analysis | Furnace tags | Flare, Flare, Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.07MW04.PV', 'CONFLICT: Flare gas Mol Wt | Flare molecular weight | Fuel Analysis row 25 (Flare MW) | MW | Flare Gas Molecular Weight (MW)', NULL, NULL, NULL, 'PHD', 'Daily E&L report | Fuel Analysis | Fuel and Flare tags | Flare, Flare, Fuel Analysis, Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.10BFI0201.PV', 'FG to acid flare', NULL, NULL, NULL, 'PHD', 'Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.10DI201.PV', 'CONFLICT: Furnace/Boiler Draft | NSF-02 – Furnace Draft', NULL, NULL, NULL, 'PHD', 'FURNACE DRAFT', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.10FI106N.PV', 'CONFLICT: FG to NSF-1 | GAS – NSF-1 | FG to NSF-1', NULL, NULL, NULL, 'PHD', 'Fuel Analysis | Fuel and Flare tags, Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.10FI106N.PV+GWA.10FI210.PV', 'FG to NSF', NULL, NULL, NULL, 'Calculated_Expression', 'Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.10FI201.PV', 'RN+HN', (SELECT unit_id FROM unit_master WHERE unit_code = 'NSF_2' LIMIT 1), NULL, NULL, 'PHD', 'T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.10FI210.PV', 'CONFLICT: FG to NSF-2 | GAS – NSF-2 | FG to NSF-2', (SELECT unit_id FROM unit_master WHERE unit_code = 'NSF_2' LIMIT 1), NULL, NULL, 'PHD', 'Fuel Analysis | Fuel and Flare tags, Fuel and Flare tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.10FIC402N.PV', 'LPG Stablizer', NULL, NULL, NULL, 'PHD', 'RECOVERABLE CONDENSATE', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.10TAH101.PV', 'CONFLICT: Stack temp | Stack temp – NSF-01', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.10TI205.PV', 'CONFLICT: Stack temp | Stack temp – NSF-02', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.13FI_0101.PV', 'Air to Nitrogen plant', NULL, NULL, NULL, 'PHD', 'Air tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.13FI_0102.PV', 'CONFLICT: Instrument air | Instrument air header', NULL, NULL, NULL, 'PHD', 'Air tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.13FI_0103.PV', 'Plant air', NULL, NULL, (SELECT parameter_id FROM parameter_master WHERE parameter_code = 'PLANT_AIR' LIMIT 1), 'PHD', 'Air tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48AI0701.PV', 'CONFLICT: Excess O2 | Excess O2 – HGU 48 F-01', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48FC0302.PV', 'CONFLICT: NG Feed to HGU | NG as HGU Feed | NG feed to HGU | NG as HGU Feed', NULL, NULL, NULL, 'PHD', 'Fuel and Flare tags, Fuel and Flare tags | NG Tags, NG Tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48FC0303.PV', 'CONFLICT: Naphtha Feed to HGU | Naphtha feed to HGU', NULL, NULL, NULL, 'PHD', 'Fuel Analysis | Fuel and Flare tags, Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48FC0304.PV', 'Recycle Hydrogen', NULL, NULL, NULL, 'PHD', 'Hydrogen balance', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48FC1901.PV', 'CONFLICT: HGU FG | HGU FG/NG | NG as HGU Fuel', NULL, NULL, NULL, 'PHD', 'Fuel Analysis | Fuel and Flare tags | NG Tags, Fuel and Flare tags, NG Tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48FC1902.PV', 'CONFLICT: FUEL NAPHTHA TO HGU | Fuel Naphtha to HGU', NULL, NULL, NULL, 'PHD', 'Fuel Analysis | Fuel and Flare tags, Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48FI0108.PV', 'CONFLICT: HGU | Inst air HGU', NULL, NULL, NULL, 'PHD', 'Air tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48FI0310.PV', 'HGU', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48FI0311.PV', 'HGU', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48FI0901.PV', 'HGU', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48FY1501.PV', 'CONFLICT: H2 Product | HGU | Product H2 | Product H2 | HGU', NULL, NULL, NULL, 'PHD', 'Fuel and Flare tags, Fuel and Flare tags | Hydrogen balance | T\'puts, Hydrogen balance, T\'puts', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48PC0702.PV', 'CONFLICT: Furnace/Boiler Draft | HGU 48 F-01 – Furnace Draft', NULL, NULL, NULL, 'PHD', 'FURNACE DRAFT', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48TC0803.PV', 'CONFLICT: Pre-heat – HGU 48 F-01 | Preheat temp', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48TI0704.PV', 'CONFLICT: Stack temp | Stack temp – HGU 48 F-01', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.48TI1903.PV', 'CONFLICT: Comb air temp | Combustion air temp. – HGU 48 F-01', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.49AI3701.PV', 'CONFLICT: Excess O2 | Excess O2 – HDT 49 F-01', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.49FC1402.PV', 'Fresh Feed', (SELECT unit_id FROM unit_master WHERE unit_code = 'DHYT' LIMIT 1), NULL, NULL, 'PHD', 'T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.49FI0101.PV', 'HDT', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.49FI0102.PV', 'CONFLICT: HDT | Inst air HDT', NULL, NULL, NULL, 'PHD', 'Air tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.49FI0104.PV', 'HDT', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.49FI1901A.PV', 'HDT', NULL, NULL, NULL, 'PHD', 'Hydrogen balance', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.49FI2653.PV', 'HDT', NULL, NULL, NULL, 'PHD', 'Hydrogen balance', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.49FI3402.PV', 'TG Condensate to HDT', NULL, NULL, NULL, 'PHD', 'CRS RECOVERY', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.49FI3701.PV', 'FG to HDT', NULL, NULL, NULL, 'PHD', 'Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.49PC2201b.OP', 'Flaring', NULL, NULL, NULL, 'PHD', 'Hydrogen balance', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.49TI1402.PV', 'CONFLICT: Pre-heat – HDT 49 F-01 | Preheat temp', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.49TI3701.PV', 'CONFLICT: Stack temp | Stack temp – HDT 49 F-01', NULL, NULL, NULL, 'PHD', 'Furnace tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.50FI_0404.PV', 'CONFLICT: NA | Stripped water generation', NULL, NULL, NULL, 'PHD', 'Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.51AFC_1401.PV', 'FG to SRU', (SELECT unit_id FROM unit_master WHERE unit_code = 'SRU' LIMIT 1), NULL, NULL, 'PHD', 'Fuel and Flare tags', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.51AFC_1502.PV', 'SRU', (SELECT unit_id FROM unit_master WHERE unit_code = 'SRU' LIMIT 1), NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.52FC_0115.PV*1.20', '( Gaseous+Liquid)', (SELECT unit_id FROM unit_master WHERE unit_code = 'AIR_SEPARATION_PLANT' LIMIT 1), NULL, NULL, 'Calculated_Expression', 'T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('(GWA.53FC_1401B.PV+GWA.53FI_0101.PV+GWA.53FI_0102.PV)', NULL, NULL, NULL, NULL, 'Calculated_Expression', NULL, 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.53FI_0302.PV', 'To INDMAX AFC', NULL, NULL, (SELECT parameter_id FROM parameter_master WHERE parameter_code = 'TO_INDMAX_AFC' LIMIT 1), 'PHD', 'CRS RECOVERY', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.53FI_0902.PV', 'To INDMAX WGC-1', NULL, NULL, NULL, 'PHD', 'CRS RECOVERY', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.53FI_0903.PV', 'To INDMAX WGC-2', NULL, NULL, NULL, 'PHD', 'CRS RECOVERY', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('(GWA.53FI_0903.PV+GWA.53FI_0902.PV)', NULL, NULL, NULL, NULL, 'Calculated_Expression', NULL, 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.53FI_5103.PV', 'INDMAX', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.53FI_5104.PV', 'Condensate to New Units ex-INDMAX', NULL, NULL, NULL, 'PHD', 'Boilers Tag, CRS RECOVERY, CRS RECOVERY | Boilers Tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.53FI_5401.PV', 'CONFLICT: INDMAX | Inst air INDMAX', NULL, NULL, NULL, 'PHD', 'Air tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.53FI_5405.PV', 'FG to INDMAX', NULL, NULL, NULL, 'PHD', 'Fuel and Flare tags', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.53FY_1602.PV', 'INDMAX', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.55FIC0107.PV', 'Feed to 3-CS', (SELECT unit_id FROM unit_master WHERE unit_code = '3_CS' LIMIT 1), NULL, NULL, 'PHD', 'T\'puts', 'Partially_Mapped', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.55FT3502.PV', 'INDMAX INCl 3-CUT SPLITTER', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('GWA.PSHH102A.PV', 'CONFLICT: Furnace/Boiler Draft | NSF-01 – Furnace Draft', NULL, NULL, NULL, 'PHD', 'FURNACE DRAFT', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG3-FI-101', 'CONFLICT: HP STG-3 | HP Steam in | STG-3 HP Steam In | STG-3', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL, STGs tag, STGs tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG3-FI-102', 'CONFLICT: MP STG-3 | MP Steam out | STG-3 MP Steam Out | STG-3', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL, STGs tag, STGs tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG3-FI-103', 'CONFLICT: LP STG-3 | LP Steam out | STG-3 LP Steam Out | STG-3', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL, STGs tag, STGs tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG3-FI-104', 'CONFLICT: STG-3 Turbine Condensate | Turbine condensate', NULL, NULL, NULL, 'PHD', 'STGs tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG3-GEN-MW', 'CONFLICT: Power output | STG-3 Power Output | CPP POWER – STG-3', NULL, NULL, NULL, 'PHD', 'STGs tag, STGs tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG3-PI-51A', 'CONFLICT: Condenser vacuum | STG-3 Surface Condenser Vacuum', NULL, NULL, NULL, 'PHD', 'STGs tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG4-FI-220', 'CONFLICT: STG-4 Turbine Condensate | Turbine condensate', NULL, NULL, NULL, 'PHD', 'STGs tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG4-FI-228', 'CONFLICT: HP STG-4 | HP Steam in | STG-4 HP Steam In | STG-4', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL, STGs tag, STGs tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG4-FI-229', 'CONFLICT: MP STG-4 | MP Steam out | STG-4 MP Steam Out | STG-4', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL, STGs tag, STGs tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG4-FI-230', 'CONFLICT: LP STG-4 | LP Steam out | STG-4 LP Steam Out | STG-4', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL, STGs tag, STGs tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG4-GEN-MW', 'CONFLICT: Power output | STG-4 Power Output', NULL, NULL, NULL, 'PHD', 'STGs tag, STGs tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG4-PI-5202A', 'CONFLICT: Condenser vacuum | STG-4 Surface Condenser Vacuum', NULL, NULL, NULL, 'PHD', 'STGs tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG5-FI-4201', 'CONFLICT: STG-5 Turbine Condensate | Turbine condensate', NULL, NULL, NULL, 'PHD', 'STGs tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG5-FI-5151', 'CONFLICT: HP STG-5 | HP Steam in | STG-5 HP Steam In | STG-5', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL, STGs tag, STGs tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG5-FI-5251', 'CONFLICT: MP STG-5 | MP Steam out | STG-5 MP Steam Out | STG-5', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL, STGs tag, STGs tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG5-FI-5351', 'CONFLICT: LP STG-5 | LP Steam out | STG-5 LP Steam Out | STG-5', NULL, NULL, NULL, 'PHD', 'STEAm TAGS BL, STGs tag, STGs tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG5-GEN-MW', 'CONFLICT: Power output | STG-5 Power Output', NULL, NULL, NULL, 'PHD', 'STGs tag, STGs tag | STEAm TAGS BL', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

INSERT INTO tag_master (tag_name, description, unit_id, equipment_id, parameter_id, tag_type, source_sheet, verification_status, is_active)
VALUES ('TG5-PI-5143A', 'CONFLICT: Condenser vacuum | STG-5 Surface Condenser Vacuum', NULL, NULL, NULL, 'PHD', 'STGs tag', 'Pending_Verification', 1)
ON DUPLICATE KEY UPDATE
  description = COALESCE(VALUES(description), description),
  unit_id = COALESCE(VALUES(unit_id), unit_id),
  equipment_id = COALESCE(VALUES(equipment_id), equipment_id),
  parameter_id = COALESCE(VALUES(parameter_id), parameter_id),
  tag_type = VALUES(tag_type),
  source_sheet = COALESCE(VALUES(source_sheet), source_sheet),
  verification_status = VALUES(verification_status),
  is_active = VALUES(is_active);

