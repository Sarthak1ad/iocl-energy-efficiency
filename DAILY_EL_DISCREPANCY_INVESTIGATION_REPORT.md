# Daily E&L Report — Calculation Discrepancy Investigation Report

**Reporting Snapshot Date:** `2026-12-07` (`2026-12-06 07:00:00` to `2026-12-07 07:00:00`)  
**Source Workbook:** `Energy and Loss report Master 2026.xlsm`  
**Database:** MySQL 8.0 `iocl_energy_portal` (`tag_master`, `tag_readings`)

---

## 1. Summary of Root Causes Found

1. **Unreported Excel Manual Overrides in Upstream Sheets:**
   - `Fuel and Flare tags !F58` (`DCU IFO`) has `=V51*0+4.8` (**4.8000 MT** manual override) instead of `7.2218 MT` from `GWA.03FI703.PV - GWA.03FI701.PV`.
   - `Summary !D8` (`Boiler 7 FG`) has `='Boilers Tag '!T1467*0+1.2*24` (**28.8000 MT** manual override) instead of `~12.3 MT` from `11-FT-704`.
   - `Summary !E6` & `Summary !D6` (`Boiler 5 FO/FG`) multiply `Boilers Tag ` values by `*0` (Boiler 5 offline), whereas `11-FI-5A` / `11-FI-4` had non-zero sensor noise in `tag_readings`.
2. **Incorrect Process Fuel Gas Tag Scope:**
   - `Fuel and Flare tags !G56:G61` sums `NSF + CDU + DCU + HDT + HGU(0) + ISOM` and **excludes** `SRU` (`GWA.51AFC_1401.PV`, which had `-1516.125` stale/negative in Excel) and `INDMAX` (`GWA.53FI_5405.PV`). Our initial Python engine included those two tags.
3. **Purge Gas Hardcoded Snapshot vs PHD Formula:**
   - `Fuel and Flare tags !I60` computes `Purge Gas = (GWA.48FC0303.PV + GWA.48FC0302.PV - GWA.48FY1501.PV) * 24 / 1000`. Python now computes this directly from MySQL `tag_readings` for all dates.
4. **Remaining Genuine Differences (Preserved Transparently):**
   - **10-min vs 1.5-min/1h Sampling:** MySQL `tag_readings` stores 10-minute samples (144/day), whereas Excel `PHDGetData` used 1-hour (24/day) or 1.5-minute (~960/day) intervals, explaining minor `0.004%`–`0.65%` deltas (and `2.65%` on `LPG make up` / `4.47%` on `FGRS recovery` due to `AVERAGE(FI02*MW04)` vs `AVG(FI02)*AVG(MW04)`).
   - **Missing Tag (`HDT 49 F-01 Draft`):** `GWA.49PI_3712A.PV` has `0` rows in `tag_readings` (`NULL` preserved).
   - **Excel Stale Negative Air Readings:** `Air tags!G32/K32` cached `-556,973.52` / `-453,511.62` (`Confidence 50`), whereas MySQL `tag_readings` has clean positive readings (`4,345.35` / `3,458.82` Nm3/hr).

---

## 2. Discrepancy Investigation & Before/After Table (`2026-12-07`)

| Excel Cell | Metric | Original Formula | Upstream Dependencies | Root Cause | Correction Made | Excel Value | Python Before | Python After | Diff (%) | Validation Status |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| `E6` | Crude T'put (MT) | Manual `3615` | `Daily E&L report!E6` | Manual input | Preserved as manual input | 3,615.0000 | 3,615.0000 | **3,615.0000** | 0.000% | `EXACT_OR_MATCH` |
| `O7` | Fuel Oil (MT) | `='Fuel and Flare tags '!F63` | `CDU`, `DCU` (`=V51*0+4.8`), `Summary!E4:E8` (`B5*0`) | Excel `DCU=4.8` & `B5=0` overrides | Excluded `B5` (`*0`); added explicit `DCU=4.8` override toggle | 92.4178 | 94.8273 | **92.3038** | 0.123% | `SAMPLING_INTERVAL_DELTA` |
| `O8` | Fuel Gas (MT) | `='Fuel and Flare tags '!G63` | `G56:G61` (excl. SRU/INDMAX) + `Summary!D8` (`1.2*24`) | Included SRU/INDMAX + missed `B7=28.8` override | Matched `G56:G61` tag list + `B7=28.8` override toggle | 124.4246 | 108.2582 | **124.4350** | 0.008% | `EXACT_OR_MATCH` |
| `O10` | Purge Gas (MT) | `='Fuel and Flare tags '!I63` | `AL51 + AX51 - AN51` (`48FC0303 + 48FC0302 - 48FY1501`) | Used snapshot instead of PHD formula | Computed directly from MySQL `tag_readings` | 65.1962 | 65.1962 (snap) | **65.2884** | 0.142% | `SAMPLING_INTERVAL_DELTA` |
| `E7` | Fuel (MT) | `=O13-4` | `SUM(O7:O12) - 4` | Upstream `O7`/`O8` deltas | Fixed `O7`/`O8`/`O10` upstream | 317.0025 | 303.2538 | **316.9994** | 0.001% | `EXACT_OR_MATCH` |
| `E8` | Fuel (% on crude) | `=E7*100/E6` | `E7`, `E6` | Upstream `E7` delta | Fixed `E7` | 8.7691 | 8.3888 | **8.7690** | 0.001% | `EXACT_OR_MATCH` |
| `E10` | Fuel & loss (MT) | `=E7+E20` | `E7`, `Flare!D34` | Upstream `E7` delta | Fixed `E7` | 319.0005 | 305.2472 | **318.9928** | 0.002% | `EXACT_OR_MATCH` |
| `E11` | Fuel & loss (%) | `=E8+E9` | `E8`, `E9` | Upstream `E7` delta | Fixed `E7` | 8.8244 | 8.4439 | **8.8241** | 0.002% | `EXACT_OR_MATCH` |
| `E12` | MBN | `=L21/L22/O22` | `E11`, `Q13/O13`, `D46`, `O22=6.2` | Upstream `E7`/`O8` delta | Fixed `O7`/`O8`/`O10` | 76.4048 | 72.7803 | **76.3897** | 0.020% | `EXACT_OR_MATCH` |
| `E13` | EII | `=E12*H12` | `E12`, `H12=1.26` | Upstream `E12` delta | Fixed `E12` | 96.2700 | 91.7032 | **96.2510** | 0.020% | `EXACT_OR_MATCH` |
| `E14` | OA (%) | Manual `100` | `Daily E&L report!E14` | Manual input | Preserved as manual input | 100.0000 | 100.0000 | **100.0000** | 0.000% | `EXACT_OR_MATCH` |
| `E44` | Steam Peak (TPH) | `='Summary '!C10` | `Boilers Tag!B1468` (simultaneous max) | Summed individual peaks instead of per-timestamp sum | Added `get_simultaneous_sum_peak` | 79.6600 | 77.3700 | **78.1300** | 1.921% | `SAMPLING_INTERVAL_DELTA` |
| `D143/5` | Air Balance | `='Air tags'!G32,K32` | `GWA.13FI_0101.PV`, `GWA.13FI_0102.PV` | Excel cached stale negative (`Conf=50`) | Preserved clean MySQL `tag_readings` | -556,973.52 | 4,345.35 | **4,345.35** | 100.78% | `UNRESOLVED_EXCEL_STALE` |
| `E130` | HDT 49 F-01 Draft | `=+'FURNACE DRAFT'!H33` | `GWA.49PI_3712A.PV` | `0` rows in `tag_readings` | Preserved `NULL` | -4.6400 | NULL | **NULL** | — | `PENDING_SOURCE_DATA` |
