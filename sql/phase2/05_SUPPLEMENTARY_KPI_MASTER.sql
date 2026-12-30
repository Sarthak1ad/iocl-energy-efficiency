-- =============================================================================
-- 05_SUPPLEMENTARY_KPI_MASTER.sql
-- Adds 5 workbook-backed KPI definitions pending unit confirmation
-- from IOCL_KPI_MASTER.xlsx (is_active = 0, measurement_unit = NULL).
-- Excludes SEC (not present in source workbook).
-- =============================================================================
USE iocl_energy_portal;

INSERT IGNORE INTO kpi_master (kpi_code, kpi_name, measurement_unit, is_active) VALUES
('BOILER_EFFICIENCY', 'Efficiency', NULL, 0),
('BOILER_DESIGN_EFFICIENCY', 'Design efficiency', NULL, 0),
('SFR_SPECIFIC_STEAM_CONS', 'SFR/Specific steam consumption', NULL, 0),
('SPECIFIC_STEAM_CONS', 'Specific steam consumption', NULL, 0),
('EFFICIENCY_FINAL', 'EFFICIENCY FINAL', NULL, 0);
