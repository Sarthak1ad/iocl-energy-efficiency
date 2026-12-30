-- =============================================================================
-- 06_TAG_READINGS.sql
-- IOCL Guwahati Refinery EII & Throughput Portal (MySQL 8.0)
-- Source: PHD_Tag_Values_EII_TAGS_10Minutes.xlsx (2026-10-01 06:00 to 2026-12-20 10:00)
-- Exported CSV: D:/ReportEIIIOCLFrontend/sql/data/06_tag_readings_2026_10_to_12.csv (2,283,054 non-null readings)
--
-- Note: Direct multi-million-row INSERTs (~160 MB) exceed MySQL Workbench editor limits.
-- This script uses a temporary staging table + LOAD DATA LOCAL INFILE + INSERT IGNORE
-- so uq_tag_timestamp (tag_id, reading_timestamp) is safely respected.
-- Prerequisite if local_infile is disabled: SET GLOBAL local_infile = 1;
-- =============================================================================
USE iocl_energy_portal;

CREATE TEMPORARY TABLE tmp_tag_readings_stage (
  tag_name VARCHAR(150) NOT NULL,
  reading_timestamp DATETIME NOT NULL,
  tag_value DECIMAL(20,6) NULL,
  confidence INT NULL,
  data_source VARCHAR(100) NULL
);

LOAD DATA LOCAL INFILE 'D:/ReportEIIIOCLFrontend/sql/data/06_tag_readings_2026_10_to_12.csv'
INTO TABLE tmp_tag_readings_stage
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(tag_name, reading_timestamp, tag_value, confidence, data_source);

INSERT IGNORE INTO tag_readings (tag_id, reading_timestamp, tag_value, confidence, data_source)
SELECT tm.tag_id, s.reading_timestamp, s.tag_value, s.confidence, s.data_source
FROM tmp_tag_readings_stage s
JOIN tag_master tm ON tm.tag_name = s.tag_name;

DROP TEMPORARY TABLE tmp_tag_readings_stage;
