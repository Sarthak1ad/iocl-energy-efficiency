-- =============================================================================
-- 04_KPI_MASTER.sql
-- IOCL Guwahati Refinery EII & Throughput Portal (MySQL 8.0)
-- Safe, idempotent insert for 29 verified KPIs.
-- =============================================================================
USE iocl_energy_portal;

INSERT IGNORE INTO kpi_master (kpi_code, kpi_name, measurement_unit, is_active) VALUES
('EII', 'EII', '-', 1),
('MBN', 'MBN', '-', 1),
('CUMM_EII', 'Cumm. EII', '-', 1),
('CUMM_MBN', 'Cumm. MBN', '-', 1),
('OA', 'OA', '%', 1),
('CRUDE_TPUT_MT', 'Crude T\'put', 'MT', 1),
('CRUDE_TPUT_TMT', 'Crude T\'put , TMT', 'TMT', 1),
('UNIT_TPUT_MT_DAY', 'T\'put (MT/DAY)', 'MT/DAY', 1),
('FUEL_MT', 'Fuel', 'MT', 1),
('FUEL_PCT_CRUDE', 'Fuel (% on crude)', '% on crude', 1),
('LOSS_PCT_CRUDE', 'Loss', '% on crude', 1),
('FUEL_AND_LOSS_MT', 'Fuel & loss', 'MT', 1),
('FUEL_AND_LOSS_PCT_CRUDE', 'Fuel & loss (% on crude)', '% on crude', 1),
('TPS_FUEL_ON_CRUDE', 'TPS fuel on crude', '% on crude', 1),
('FLARE_LOSS_KGH', 'Flare loss for the day, kg/h', 'kg/h', 1),
('TOTAL_FLARE_LOSS_MTD', 'Total flare loss , MT/day', 'MT/day', 1),
('FLARE_MONETARY_LOSS', 'Monetary Loss , INR /day', 'INR/day', 1),
('FLARE_LOSS_MT', 'FLARE LOSS, MT', 'MT', 1),
('STANDARD_ENERGY_MMBTU_DAY', 'Total standard Energy calculation, MMbtu/day', 'MMbtu/day', 1),
('PRESENT_STD_ENERGY_KBTU', 'Present Standard Energy kBTU', 'kBTU', 1),
('STUDY_2024_STD_ENERGY_KBTU', '2024 study Standard Energy, KBTU', 'KBTU', 1),
('ACTUAL_ENERGY_MBTU_DAY', 'Total Energy', 'MBTU/Day', 1),
('THERMAL_ENERGY_MBTU_DAY', 'Thermal Energy', 'MBTU/Day', 1),
('ELECTRICAL_ENERGY_MBTU_DAY', 'Electrical Energy', 'MBTU/Day', 1),
('FURNACE_EFFICIENCY_DESIGN', 'Design Efficiency (%)', '%', 1),
('FURNACE_EFFICIENCY_ACTUAL', 'Actual Efficiency  (%)', '%', 1),
('FURNACE_FUEL_EFFICIENCY', 'Fuel Efficiency(%)', '%', 1),
('BOILER_EFFICIENCY_STEAM', 'Efficiency (%) (steam)', '%', 1),
('BOILER_EFFICIENCY_BFW', 'Efficiency (%) (BFW)', '%', 1);
