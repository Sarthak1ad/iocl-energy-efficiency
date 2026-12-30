-- =============================================================================
-- 01_PHASE2_SCHEMA_CHANGES.sql
-- Makes equipment_master.unit_id nullable so valid equipment records with
-- unconfirmed alias parents (30 rows) or MISSING parent (1 row) can be stored
-- with unit_id = NULL without inventing fake unit IDs.
--
-- Foreign-key preservation:
--   In MySQL 8.0, MODIFY COLUMN unit_id INT NULL preserves the existing
--   CONSTRAINT `fk_equipment_unit` FOREIGN KEY (`unit_id`) REFERENCES `unit_master` (`unit_id`).
--   In MySQL, a NULL foreign-key value is permitted and passes FK validation.
-- =============================================================================
USE iocl_energy_portal;

ALTER TABLE equipment_master
  MODIFY COLUMN unit_id INT NULL;
