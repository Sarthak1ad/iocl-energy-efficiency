# IOCL Guwahati Refinery — Streamlit Frontend Blueprint

> **Scope:** Planning & architecture blueprint derived from `Energy and Loss report Master 2026.xlsm` (30 worksheets + 10 chartsheets, 44 cataloged tables/sections, 71 confirmed cross-sheet formula edges) and the populated `iocl_energy_portal` MySQL 8.0 database. No frontend code or SQL changes are executed in this phase.

---

## 1. Executive Summary

- **Source Workbook:** 40 total sheets (`25` visible worksheets, `5` hidden worksheets, `10` chartsheets).
- **Cataloged View Tables:** **44** distinct tables/sections (`VT-01` through `VT-44` in `VIEW_TABLE_CATALOG.xlsx`).
- **Recommended Streamlit Pages:** **8 pages** (replacing 30 fragmented worksheets with a connected, drill-down reporting experience).
- **Backend-Only / Legacy Sheets:** **11 sheets** (`8` raw `PHDGetData` tag-staging sheets + `STG-BOILER LOADS` + legacy `FO` + legacy `Sheet3`), with raw tags accessible only via the **Tag & Historian Explorer** page.

---

## 2. Recommended Streamlit Page Architecture (8 Pages)

| # | Streamlit Page | Consolidated Excel Sheets / Tables | Role & Drill-Downs |
| --- | --- | --- | --- |
| **1** | **Executive Dashboard (Daily E&L)** | `Daily E&L report` (`VT-01`..`VT-05`), `Chart11`–`Chart20` equivalents | **Main Hub:** Date KPI cards (`Crude T'put`, `Fuel`, `Loss`, `F&L%`, `MBN`, `EII`, `OA`), Flare & FGRS summary, Fuel & NG break-up, Primary Utility Demand. Links directly to Pages 2–7. |
| **2** | **EII & Unit Throughput** | `Daily EII` (`VT-09`..`VT-11`), `T'puts` (`VT-15`), `Cumm MBNEII` (`VT-12`..`VT-13`), `Day Wise T'put, MBN, FL, EII` (`VT-14`) | **Main View:** Refinery & 14-unit EII table + MTD cumulative MBN/EII trend.<br>**Drill-Down:** `T'puts` (17 unit feed/product tags & MT/day conversion) + `Daily EII Energy Breakup`. |
| **3** | **ENCON Daily Operating Reports (RHQ & GR)** | `RHQ ENCON DOR` (`VT-16`..`VT-17`), `GR ENCON DOR` (`VT-18`..`VT-19`) | **Combined View (2 Tabs: RHQ Format / GR Format):** Furnace & Boiler performance (% O2, Stack Temp, MSD, Preheat), ENCON parameters, Fuel/NG/DM Water/MUG/PRT status. |
| **4** | **Fuel, Flare & Energy Consumption** | `Fuel Analysis` (`VT-29`), `Flare ` (`VT-30`), `Daily E&L` Fuel/Flare (`VT-02`..`VT-04`) | **Main View:** 20-day rolling fuel oil/gas/LPG/coke consumption by unit + NHV.<br>**Drill-Down:** Hourly `Flare` flow, mol. wt., FGRS recovery & monetary loss (INR/day). |
| **5** | **TPS & Steam Power Operations** | `TPS DOR` (`VT-20`), `Summary ` (`VT-21`..`VT-22`), `STEAM POWER RECORDS` (`VT-24`) | **Main View:** Boilers 3–7 & STG 3–5 daily operating report + Grid import.<br>**Drill-Down:** `Summary` (Boilers & STG extraction/vacuum/sp. steam) + `STEAM POWER RECORDS` historical trend. |
| **6** | **Steam Balance, Hydrogen & Condensate** | `Daily Steam Balance` (`VT-31`), `STEAm TAGS BL` (`VT-39`), `Hydrogen balance` (`VT-32`), `CRS RECOVERY` (`VT-33`), `RECOVERABLE CONDENSATE` (`VT-34`), `Daily E&L` WHB/Air (`VT-06`, `VT-08`) | **3 Tabs:** (1) HP/MP/LP Steam Generation vs Consumption Balance; (2) Hourly H2 Balance & Loss; (3) CRS Steam Tracers & Condensate Recovery (with `RECOVERABLE CONDENSATE` equipment drill-down). |
| **7** | **Furnace & Boiler Efficiency** | `Furnace efficiency ` (`VT-26`..`VT-27`), `Boilers Efficiency ` (`VT-25`), `FURNACE DRAFT` (`VT-28`) | **Main View:** Design vs Actual efficiency for 5 furnaces & Boilers 3–7.<br>**Drill-Down:** RHQ furnace O2/stack/preheat table + hourly `FURNACE DRAFT` trend. |
| **8** | **PHD Tag & Master Data Explorer** | `TAG_MASTER` (295), `TAG_READINGS` (2.28M), `UNIT_MASTER` (24), `EQUIPMENT_MASTER` (66) | **Data & Admin View:** Inspect raw 10-minute PHD readings (`2026-10-01`–`2026-12-20`), filter `Authoritative (199)` vs `Supplementary (96)` tags, and inspect unmapped/pending records. |

---

## 3. Global Filters & Navigation

- **Primary Filters (Persistent Sidebar):**
  - **Report Date / Date Range:** Single-day selector (for Daily E&L, EII, DORs, TPS DOR) + Date-range selector (for 10-min `TAG_READINGS`, 20-day `Fuel Analysis`, MTD `Cumm MBNEII`).
  - **Process Unit (`unit_master`):** Filter by verified units (`CDU`, `COK`, `FCC`, `HYG`, `C5ISOM`, `DHYT`, `NSF-2`, `DIH`, `U9-FGRS`, `NHDT`, `IndAdeptG`, `IndSlect-G`, `3-CS`, `NSU`, `DIP`, `SRU`, `Bensat Reactor`, `Air Separation Plant`, `TPS`, `MSQU`, etc.) + `Unmapped / Refinery-Wide`.
  - **Equipment (`equipment_master`):** Cascading filter by Boiler (`Boiler 3`–`7`), STG (`STG-3`–`5`), Furnace (`C1A`, `03 F-01`, `49 F-01`, `48 F-01`, `56 F-01`, `10 F-001/2`), or WHB/Reboiler.
  - **Tag Scope (`tag_master`):** Toggle between `Authoritative 199 (PHD)` and `Supplementary 96` + `verification_status` filter.
- **Cross-Page Navigation (Preserving Workbook Connections):**
  - Clicking any KPI on **Page 1 (Daily E&L)** drills into **Page 2 (Daily EII)**, **Page 4 (Fuel & Flare)**, or **Page 6 (Steam/H2/CRS)**.
  - **Page 3 (RHQ/GR ENCON DOR)** links directly to **Page 7 (Furnace & Boiler Efficiency)** and **Page 5 (TPS DOR)**, mirroring the `Summary -> DOR` and `Furnace efficiency -> DOR` workbook edges.

---

## 4. Backend-Only & Excluded Sheets

- **Backend-Only (No dedicated report page; served via `TAG_READINGS` / `Page 8`):**
  - `Fuel and Flare tags `, `STGs tag `, `Boilers Tag `, `Furnace tags `, `STEAm TAGS BL`, `Air tags`, `NG Tags`, `vent & damper bypass`, `STG-BOILER LOADS` (hidden).
- **Excluded Legacy Sheets:**
  - `FO` (hidden, 2023-07 manual tank dip check) and `Sheet3` (hidden, superseded RHQ ENCON DOR template).
- **Chartsheets (`Chart11`–`Chart20`):**
  - Replaced by interactive Plotly/Altair charts embedded directly inside Pages 1–7.

---

## 5. MySQL Readiness & Gaps Before Frontend Build

- **Ready in MySQL (`iocl_energy_portal`):** `unit_master` (`24`), `equipment_master` (`66`), `parameter_master` (`137`), `kpi_master` (`34`), `tag_master` (`295`), `tag_readings` (`2,283,054` rows, `2026-10-01`–`2026-12-20`).
- **Pending Phase 3 / Missing Reference Structures:**
  1. Populate `operational_readings`, `energy_consumption`, `kpi_results`, and `kpi_targets` (from Phase 1 scripts `07`–`10` + Python calculation engine).
  2. Add reference/cache tables identified in our audit: **EII Standard Factors**, **Fuel Calorific Values (NHV)**, and **Daily Tag Averages** (for fast 20-day/monthly rollups without scanning 2.28M 10-min rows on every page load).
  3. Add equipment design specs (Design % O2, Design Stack Temp, Design Capacity/Efficiency) for `RHQ/GR ENCON DOR` and `Boilers/Furnace Efficiency` views.
