-- =============================================================================
-- 04_SUPPLEMENTARY_PARAMETER_MASTER.sql
-- Adds 38 uncertain/missing-unit parameters from IOCL_PARAMETER_MASTER.xlsx.
-- Unavailable measurement_unit is stored as NULL.
-- =============================================================================
USE iocl_energy_portal;

INSERT IGNORE INTO parameter_master (parameter_code, parameter_name, section_name, measurement_unit) VALUES
('INSTRUMENT_AIR', 'Instrument air', 'Air Tags', NULL),
('PLANT_AIR_2', 'Plant air', 'Air Tags', NULL),
('DE_AERATOR_STEAM_FLOW', 'De-aerator steam flow', 'Boilers Auxiliaries', NULL),
('DEAERATOR_4_OUTLET_TEMP', 'Deaerator-4 Outlet temp.', 'Boilers Auxiliaries', NULL),
('DM_WATER_FLOW', 'DM water flow', 'Boilers Auxiliaries', NULL),
('DM_WATER_TEMPERATURE_EX_S2C_D', 'DM water temperature
 Ex S2C/D', 'Boilers Auxiliaries', NULL),
('LPS_TO_OM_S', 'LPS to OM&S', 'Boilers Auxiliaries', NULL),
('PRDS_HPS_TO_MPS', 'PRDS HPS to MPS', 'Boilers Auxiliaries', NULL),
('PRDS_MPS_TO_LPS', 'PRDS MPS to LPS', 'Boilers Auxiliaries', NULL),
('FUEL_GAS', 'Fuel gas', 'Boilers Tag', NULL),
('FUEL_OIL', 'Fuel Oil', 'Boilers Tag', NULL),
('STACK_TEMP', 'Stack temp', 'Boilers Tag', NULL),
('STEAM_LOAD', 'Steam load', 'Boilers Tag', NULL),
('BTMPRODPCNT', 'BtmProdPcnt', 'Daily EII Operating Parameters', NULL),
('FCCWT_PCNTCOKE', 'FCCWt PcntCoke', 'Daily EII Operating Parameters', NULL),
('FEED_API_GRAVITY', 'Feed API Gravity', 'Daily EII Operating Parameters', NULL),
('FZPRESS', 'FZPress', 'Daily EII Operating Parameters', NULL),
('DAILY_EII_OPERATING_PARAMETERS_FZTEMP', 'FZTemp', 'Daily EII Operating Parameters', NULL),
('H2IN_HYGGENFD', 'H2in HygGenFd', 'Daily EII Operating Parameters', NULL),
('HYC_FEED_NAP', 'HYC Feed Nap', 'Daily EII Operating Parameters', NULL),
('HYCFEEDAGO', 'HycFeedAGO', 'Daily EII Operating Parameters', NULL),
('HYG_FEED_RATE_GAS', 'HYG Feed Rate Gas', 'Daily EII Operating Parameters', NULL),
('REFORMER_SUMTEMPDIFF', 'Reformer SumTempDiff', 'Daily EII Operating Parameters', NULL),
('H2_IN_HGU_FEED', 'H2 IN HGU FEED', 'Daily EII Parameters', NULL),
('DESIGN_MAX_CAPACITY_BBL_DAY_OR_KSCF_DAY_OR_MT_DA', 'Design/max Capacity, bbl/day or kScf/Day or MT/day', 'Daily EII Unit Capacities', 'bbl/day or kScf/Day or MT/day'),
('UTILIZED_CAPACITY_BBL_DAY_OR_MILLION_SCF_DAY', 'Utilized capacity, bbl/day or Million scf/day', 'Daily EII Unit Capacities', 'bbl/day or Million scf/day'),
('ENERGY_PARAMETERS_EII', 'EII', 'Energy Parameters', NULL),
('ENERGY_PARAMETERS_MBN', 'MBN', 'Energy Parameters', NULL),
('CRUDE_T_PUT_2', 'CRUDE T"PUT', 'Fuel & Flare Analysis', NULL),
('FGRS_RECOVERY_2', 'FGRS Recovery', 'Fuel & Flare Analysis', NULL),
('FLARE_MW', 'Flare MW', 'Fuel & Flare Analysis', NULL),
('FUEL_BREAK_UP_NG', 'NG', 'Fuel Break-up', NULL),
('ACTUAL_STACK_TEMP', 'Actual stack temp', 'Furnace O2 & Stack Temp', NULL),
('H2_FROM_HEADER', 'H2 From header', 'Hydrogen Consumption', NULL),
('NG_AS_HGU_FEED_2', 'NG as HGU Feed', 'NG Tags', NULL),
('NG_AS_HGU_FUEL_2', 'NG as HGU Fuel', 'NG Tags', NULL),
('RFG_MAKE_UP', 'RFG make-up', 'NG Tags', NULL),
('TPS_FUEL_ON_CRUDE', 'TPS fuel on crude', 'Primary Utility Demand', NULL);
