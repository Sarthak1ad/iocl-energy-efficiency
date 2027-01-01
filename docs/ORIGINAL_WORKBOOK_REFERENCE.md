# IOCL Guwahati Refinery — Original Workbook & Database Reference

Preserved reference extracted prior to clean scratch rebuild.
Source workbook: `Energy and Loss report Master 2026.xlsm` (read-only).
Formula backup: `D:\reports_formula_master_export_20270101.csv` (1,709 formulas).
MySQL backup: `D:\iocl_energy_portal_backup_20270101.sql`.

## 1. PHD Reporting Window
- Reporting date `D` covers `[D - 1 day 07:00:00, D 07:00:00)` (end-exclusive) in `tag_readings.reading_timestamp`.
- Missing or `NULL` tag readings must remain `NULL` (never silently coerced to `0`).
- Approved MySQL source tables: `unit_master`, `equipment_master`, `parameter_master`, `kpi_master`, `tag_master`, `tag_readings`, `operational_readings`, `energy_consumption`, `kpi_results`, `kpi_targets`.

## 2. Workbook Sheet & Table Inventory

### Tier 1 — PHD Source Sheets (11)
1. `Fuel and Flare tags `
2. `Boilers Tag `
3. `STGs tag `
4. `Furnace tags `
5. `STEAm TAGS BL`
6. `Air tags`
7. `NG Tags`
8. `vent & damper bypass`
9. `FURNACE DRAFT`
10. `RECOVERABLE CONDENSATE`
11. `T'puts` (`A2:O21`)

### Tier 2 — Intermediate Calculations (8 Sheets, 25 Tables T01–T25)
- `Summary `: `T01` (`A3:S11`), `T02` (`A13:M20`), `T03` (`D29:F33`), `T04` (`I12:S26`), `T05` (`A37:K41`)
- `Daily Steam Balance`: `T06` (`G4:O37`)
- `Boilers Efficiency `: `T07` (`A2:W10`)
- `Furnace efficiency `: `T08` (`H10:Y15`), `T09` (`AD9:AF27`), `T10` (`H20:W29`), `T11` (`H34:AI47`)
- `Fuel Analysis`: `T12` (`A1:AA25`), `T13` (`AB2:BD32`)
- `Flare `: `T14` (`C3:G34`), `T15` (`C36:K49`), `T16` (`T7:AH36`), `T17` (`T43:AH73`)
- `Hydrogen balance`: `T18` (`B2:P37`), `T19` (`B42:E48`), `T20` (`B51:C60`), `T21` (`J42:K50`)
- `CRS RECOVERY`: `T22` (`B2:F15`), `T23` (`B20:I27`), `T24` (`A33:F43`), `T25` (`A45:E54`)

### Tier 3 — Daily E&L Report (20 Sections D3-01 to D3-20)
- `D3-01` (`B2:E3`) through `D3-20` (`B162:D168`) on `Daily E&L report`.

### Tier 4 — Final Reports
- `Daily EII`, `Cumm MBNEII`, `RHQ ENCON DOR`, `GR ENCON DOR`, `TPS DOR`
- `Day Wise T'put, MBN, FL, EII` (`B3:J7`, split into `Day Wise T'put`, `Day Wise MBN`, `Day Wise FL`, `Day Wise EII`).
