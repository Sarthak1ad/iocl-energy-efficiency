-- =============================================================================
-- 02_SUPPLEMENTARY_UNIT_MASTER.sql
-- Adds ONLY the 5 distinct additional units/utilities (CRU, ETP, MSQU, OM&S, TPS).
-- process_type is kept NULL where unknown (never 'PENDING_VERIFICATION').
-- Unconfirmed aliases (DCU, HDT, HGU, ISOM, NSF, INDMAX, etc.) and combined
-- labels are excluded and tracked in reports/phase2_unit_classification_report.csv.
-- =============================================================================
USE iocl_energy_portal;

INSERT IGNORE INTO unit_master (unit_code, unit_name, process_type, is_active) VALUES
('CRU', 'CRU', NULL, 1),   -- Distinct process unit (Catalytic Reforming Unit) not in initial 19 units
('ETP', 'ETP', NULL, 1),   -- Distinct utility/effluent plant (Effluent Treatment Plant)
('MSQU', 'MSQU', NULL, 1), -- Distinct unit block (MS Quality Upgradation Unit)
('OM_S', 'OM&S', NULL, 1), -- Distinct offsites/storage area (Oil Movement & Storage)
('TPS', 'TPS', NULL, 1);   -- Distinct utility plant (Thermal Power Station / CPP)
