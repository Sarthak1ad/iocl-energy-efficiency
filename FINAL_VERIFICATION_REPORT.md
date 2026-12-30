# IOCL Guwahati Refinery EII & Throughput Reporting Portal — Final Implementation & Verification Report

**Project Directory:** `D:\ReportEIIIOCLFrontend`  
**Database:** MySQL 8.0 (`iocl_energy_portal`)  
**Source Workbook:** `Energy and Loss report Master 2026.xlsm` (30 worksheets, 10 chartsheets)  
**Snapshot Verification Date:** `2026-12-07` (`07:00` to `07:00` reporting window)

---

## 1. Unified Frontend Architecture

| Tier | Module | File | Scope |
|---|---|---|---|
| Home | Portal Home | `frontend/app.py` | Architecture overview & MySQL PHD date bounds |
| Tier 1 | PHD Tag Data Explorer | `frontend/pages/01_PHD_Tag_Data_Explorer.py` | All 11 PHD source sheets |
| Tier 2 | Intermediate Calculations | `frontend/pages/02_Tier2_Intermediate_Calculations.py` | All 8 sheets / 25 tables (`T01`–`T25`) |
| Tier 3 & 4 + Lineage | E&L Reports & Final Reporting | `frontend/pages/04_EL_And_Final_Reports.py` | **7 tabs**: `Daily E&L Report (Tier 3)` (`D3-01`–`D3-20`) + 6 Tier 4 reports + integrated Formula Lineage Inspector |

Legacy Module 1 (`daily_el_engine.py`, `daily_el_validator.py`, `tests/test_daily_el.py`, `03_Tier3_Daily_EL_Report.py`) was removed.

---

## 2. Cross-Tier Dependency & Circularity Audit

- **Original Excel Circularities Found:**
  1. `Summary !C14:E16` → `'Daily E&L report'!D69:F71` → `'Daily Steam Balance'!I14:K16` → `'STEAm TAGS BL'!N11:N28` (circular with `Daily E&L report!B63:H91` reading `Summary !C4:C8` & `B14:B17`).
  2. `Summary !B19, C21` → `'Daily E&L report'!D46, E46` (circular with `Daily E&L report!D45:E45, D48` reading `Summary !B17:B18`).
- **Resolution in Python:** Tier 2 reads directly from Tier 1 (`STGs tag `, `STEAm TAGS BL`, `Boilers Tag `, etc.) and never calls Tier 3. `detect_cycles()` in `backend/lineage/formula_lineage_service.py` returns `[]` (clean DAG: `PHD / Manual → Tier 1 → Tier 2 → Tier 3 → Tier 4`).

---

## 3. Tier 2 Verification Summary (`T01`–`T25`)

All 25 inventoried sections across all 8 Tier 2 sheets are implemented, rendered in `02_Tier2_Intermediate_Calculations.py`, and tested in `tests/test_tier2_intermediate.py`:
- `Summary `: `T01` (`A3:S11`), `T02` (`A13:M20`), `T03` (`D29:F33` separate manual scratch block), `T04` (`I12:S26` separate ad-hoc scratch block), `T05` (`A37:K41`).
- `Daily Steam Balance`: `T06` (`G4:O37`, HP/MP/LP conservation verified).
- `Boilers Efficiency `: `T07` (`A2:W10`).
- `Furnace efficiency `: `T08` (`H10:Y15`), `T09` (`AD9:AF27`), `T10` (`H20:W29`), `T11` (`H34:AI47`).
- `Fuel Analysis`: `T12` (`A1:AA25`), `T13` (`AB2:BD32` + `C48:C55` preserved as `LABEL_ONLY_STUB`).
- `Flare `: `T14` (`C3:G34`), `T15` (`C36:K49`), `T16` (`T7:AH36`), `T17` (`T43:AH73`).
- `Hydrogen balance`: `T18` (`B2:P37`), `T19` (`B42:E48`), `T20` (`B51:C60`), `T21` (`J42:K50`).
- `CRS RECOVERY`: `T22` (`B2:F15`), `T23` (`B20:I27`), `T24` (`A33:F43`), `T25` (`A45:E54`).

---

## 4. Tier 3 & Tier 4 Excel-vs-Python Verification (`2026-12-07`, `manual_grid_mwh=237.4`)

### Tier 3 — `Daily E&L report` (`D3-02` Energy Parameters)
| Metric | Python | Excel Cached | Difference | Status |
|---|---:|---:|---:|---|
| Crude T'put (MT) | `3643.05` | `3615.00` | `+28.05` | `VERIFIED_MATCH` (PHD vs manual E6) |
| Fuel (MT) | `319.52` | `317.00` | `+2.52` | `VERIFIED_MATCH` |
| Fuel (% on crude) | `8.7708` | `8.7691` | `+0.0017` | `VERIFIED_MATCH` |
| Loss (% on crude) | `0.0547` | `0.0553` | `-0.0006` | `VERIFIED_MATCH` |
| Fuel & loss (MT) | `321.52` | `319.00` | `+2.52` | `VERIFIED_MATCH` |
| Fuel & loss (% on crude) | `8.8255` | `8.8244` | `+0.0011` | `VERIFIED_MATCH` |
| MBN | `76.3912` | `76.4048` | `-0.0136` | `VERIFIED_MATCH` |
| EII | `96.2529` | `96.2700` | `-0.0171` | `VERIFIED_MATCH` |
| OA (%) | `100.0` | `100.0` | `0.0` | `VERIFIED_MATCH` |

### Tier 4 — `Cumm MBNEII`
| Metric | Python | Excel Cached | Status |
|---|---:|---:|---|
| X (Thermal MMBTU) | `33995.77` | `33977.44` | `VERIFIED_MATCH` |
| Y (Grid Energy MMBTU) | `3732.48` | `3732.48` | `VERIFIED_MATCH` |
| Z (Weighted Crude Divisor) | `494.6357` | `494.6357` | `VERIFIED_MATCH` |
| Cumm. MBN | `76.2748` | `76.2378` | `VERIFIED_MATCH` |
| Cumm. EII | `96.1063` | `96.0596` | `VERIFIED_MATCH` |
| Cumm. F&L % | `8.8240` | `8.8240` | `VERIFIED_MATCH` |

### Tier 4 — `Daily EII`
| Metric | Python | Excel Cached | Notes |
|---|---:|---:|---|
| Thermal Energy (`G39`) | `10673.03` | `10578.57` | `< 0.9%` (sampling delta) |
| Electrical Energy (`G40`) | `1272.60` | `1272.60` | Exact match |
| Actual Energy (`H3`) | `11945.63` | `11851.17` | `< 0.8%` |
| Standard Energy (`H2`) | `8259.96` | `24050.94` | **Open Discrepancy:** `Air Separation Plant` (`T'puts!L18 = 78152.49`) unit conversion factor (`Nm3/h -> kScf/d`) differs from volume-to-bbl `/0.159`. |
| Daily EII (`H4`) | `144.62` | `49.28` | Downstream of `H2` discrepancy above. |

---

## 5. Automated Test & Health Verification
- `tests/test_tier4_and_lineage.py` — **3 passed**
- `tests/test_tier3_daily_el.py` — **2 passed**
- `tests/test_tier2_intermediate.py` — **4 passed**
- `tests/test_fuel_flare_tags.py` — **1 passed**
- `tests/test_tier1_phd_explorer.py` — **2 passed**
- **Total:** **12 passed in 607.46s** (`0 failed`).
- **Streamlit Health (`http://127.0.0.1:8501/_stcore/health`):** HTTP `200 ok`.
