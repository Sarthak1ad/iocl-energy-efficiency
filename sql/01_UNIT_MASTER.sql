-- =============================================================================
-- 01_UNIT_MASTER.sql
-- IOCL Guwahati Refinery EII & Throughput Portal (MySQL 8.0)
-- Safe, idempotent insert for 19 verified process units.
-- =============================================================================
USE iocl_energy_portal;

INSERT IGNORE INTO unit_master (unit_code, unit_name, process_type, is_active) VALUES
('3_CS', '3-CS', 'HC1', 1),
('AIR_SEPARATION_PLANT', 'Air Separation Plant', 'U79', 1),
('BENSAT_REACTOR', 'Bensat Reactor', 'BSAT', 1),
('C5ISOM', 'C5ISOM', NULL, 1),
('CDU', 'CDU', 'SCU', 1),
('CG_SPLITTER', 'CG splitter', 'CONV', 1),
('COK', 'COK', 'DC', 1),
('DHYT', 'DHYT', 'DUS', 1),
('DIH', 'DIH', 'DIH', 1),
('DIP', 'DIP', NULL, 1),
('FCC', 'FCC', 'FCC', 1),
('HYG', 'HYG', 'HSN', 1),
('INDADEPTG', 'IndAdeptG', 'GOCT', 1),
('INDSLECT_G', 'IndSlect-G', 'GOCT', 1),
('NHDT', 'NHDT', 'C4C6', 1),
('NSF_2', 'NSF-2', 'CONV', 1),
('NSU', 'NSU', 'CONV', 1),
('SRU', 'SRU', 'SRU', 1),
('U9_FGRS', 'U9-FGRS', 'FGRS', 1);
