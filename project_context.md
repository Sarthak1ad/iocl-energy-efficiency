# IOCL Energy Efficiency Portal — Project Context

Combined source context of core documentation, configuration, database layer, reporting/T'Put engine, and accounts modules (updated after pulling `origin/main`).

> Secrets (such as `SECRET_KEY` defaults or database passwords) are masked as `<REDACTED>`. Large SQL dumps and `.env` are excluded.

## Recent Git Commits (`main`)

```text
ad5a591 Cell Every situtaion Apply
65fdc59 Editeble evry cell
236ea10 tput Dynamic Approch
3c38bac Admin Mangment
90c3c0b Strimlite To Dijango
```

## Table of Contents

- **1. Documentation & Architecture**
  - `FINAL_VERIFICATION_REPORT.md`
  - `DAILY_EL_DISCREPANCY_INVESTIGATION_REPORT.md`
  - `docs/ORIGINAL_WORKBOOK_REFERENCE.md`
- **2. Core Config & Database Layer**
  - `django_portal/settings.py`
  - `django_portal/urls.py`
  - `database/mysql_config.py`
  - `database/mysql_connection.py`
  - `database/mysql_read_service.py`
- **3. Reports, Models & TPUT Engine**
  - `reports/models.py`
  - `reports/urls.py`
  - `reports/views.py`
  - `reports/services/tput_formula_engine.py`
  - `reports/services/tput_service.py`
  - `reports/services/dynamic_tput_service.py`
  - `reports/services/dynamic_seed_service.py`
  - `reports/services/cell_registry_service.py`
- **4. Accounts**
  - `accounts/models.py`
  - `accounts/views.py`

---

## 1. Documentation & Architecture

### `FINAL_VERIFICATION_REPORT.md`

```markdown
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
```

### `DAILY_EL_DISCREPANCY_INVESTIGATION_REPORT.md`

```markdown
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
```

### `docs/ORIGINAL_WORKBOOK_REFERENCE.md`

```markdown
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
```

---

## 2. Core Config & Database Layer

### `django_portal/settings.py`

```python
"""Django settings for IOCL EII & Throughput Reporting Portal."""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=False)
# Django UI does not display Excel-vs-Python comparison tables; skip 30MB .xlsm parsing on web requests.
os.environ.setdefault("IOCL_SKIP_EXCEL_SNAPSHOT", "1")

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "<REDACTED>")
DEBUG = os.getenv("DJANGO_DEBUG", "True").lower() in ("1", "true", "yes")
ALLOWED_HOSTS = ["127.0.0.1", "localhost", "*"]
CSRF_TRUSTED_ORIGINS = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
]
CSRF_COOKIE_NAME = "iocl_csrftoken"
SESSION_COOKIE_NAME = "iocl_sessionid"
CSRF_USE_SESSIONS = True

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "reports",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "django_portal.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "django_portal.wsgi.application"

from database.mysql_config import get_mysql_config

_MYSQL_CFG = get_mysql_config()

# Use MySQL iocl_energy_portal for Django portal tables alongside existing IOCL master/PHD tables
DATABASES = {
    "default": {
        "ENGINE": "mysql.connector.django",
        "NAME": _MYSQL_CFG["database"],
        "USER": _MYSQL_CFG["user"],
        "PASSWORD": _MYSQL_CFG["password"],
        "HOST": _MYSQL_CFG["host"],
        "PORT": str(_MYSQL_CFG["port"]),
        "OPTIONS": {
            "charset": "utf8mb4",
            "use_pure": True,
            "ssl_disabled": _MYSQL_CFG["ssl_disabled"],
        },
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/accounts/login/"
```

### `django_portal/urls.py`

```python
"""Root URL configuration for IOCL EII & Throughput Reporting Portal."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("", include("reports.urls")),
]
```

### `database/mysql_config.py`

```python
"""Central MySQL configuration loader from environment variables (no hardcoded secrets)."""

import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def get_mysql_config() -> dict:
    """Return MySQL connection parameters from .env / environment variables."""
    load_dotenv(PROJECT_ROOT / ".env", override=True)
    password = os.getenv("MYSQL_PASSWORD") or os.getenv("MYSQL_PWD") or ""
    ssl_disabled = os.getenv("MYSQL_SSL_DISABLED", "True").lower() in ("1", "true", "yes")
    return {
        "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": password,
        "database": os.getenv("MYSQL_DATABASE", "iocl_energy_portal"),
        "ssl_disabled": ssl_disabled,
    }
```

### `database/mysql_connection.py`

```python
"""Central pooled MySQL connection manager for iocl_energy_portal."""

from contextlib import contextmanager
from mysql.connector import pooling

from database.mysql_config import get_mysql_config

_POOL = None


def _get_pool():
    global _POOL
    if _POOL is None:
        cfg = get_mysql_config()
        _POOL = pooling.MySQLConnectionPool(
            pool_name="iocl_portal_pool",
            pool_size=5,
            **cfg,
        )
    return _POOL


@contextmanager
def get_mysql_connection():
    """Yield a pooled MySQL connection and ensure clean close."""
    conn = _get_pool().get_connection()
    try:
        yield conn
    finally:
        conn.close()
```

### `database/mysql_read_service.py`

```python
"""Read-only MySQL query helpers for shared IOCL master and PHD tables."""

from typing import Any
import pandas as pd

from database.mysql_connection import get_mysql_connection


def fetch_all(sql: str, params: tuple | list | None = None) -> list[dict[str, Any]]:
    """Execute a read-only SELECT query and return list of dicts."""
    with get_mysql_connection() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        rows = cur.fetchall()
        cur.close()
    return rows


def fetch_df(sql: str, params: tuple | list | None = None) -> pd.DataFrame:
    """Execute a read-only SELECT query and return a pandas DataFrame."""
    return pd.DataFrame(fetch_all(sql, params))


def fetch_scalar(sql: str, params: tuple | list | None = None) -> Any:
    """Execute a read-only SELECT query and return the first column of the first row."""
    with get_mysql_connection() as conn:
        cur = conn.cursor()
        cur.execute(sql, params or ())
        row = cur.fetchone()
        cur.close()
    return row[0] if row else None
```

---

## 3. Reports, Models & TPUT Engine

### `reports/models.py`

```python
"""Minimal T'Put manual-edit persistence model (non-destructive addition only)."""

from datetime import date

from django.contrib.auth.models import User
from django.db import models


class TPutManualEdit(models.Model):
    """Stores Admin-edited manual values (Design Capacity / Density) for T'puts."""

    report_date = models.DateField(default=date(2026, 12, 7), db_index=True)
    row_index = models.PositiveSmallIntegerField()  # 3..21 matching Excel row
    column_letter = models.CharField(max_length=4)  # 'K' (Design Capacity) or 'M' (Density)
    field_label = models.CharField(max_length=64)
    process_name = models.CharField(max_length=80)
    value_text = models.CharField(max_length=100, blank=True, default="")
    numeric_value = models.FloatField(null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name="tput_manual_edits")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_tput_manual_edit"
        unique_together = [("report_date", "row_index", "column_letter")]
        ordering = ["row_index", "column_letter"]

    def __str__(self) -> str:
        return f"{self.report_date} R{self.row_index:02d}{self.column_letter}={self.value_text}"


class TPutFormula(models.Model):
    """Stores T'puts Excel formulas in MySQL with stable IDs and versioning."""

    formula_id = models.CharField(max_length=40, primary_key=True)  # e.g. FRM_TPUT_R03_H
    row_index = models.PositiveSmallIntegerField()
    column_letter = models.CharField(max_length=4)  # 'H', 'L', or 'O'
    excel_cell = models.CharField(max_length=12, unique=True)  # e.g. 'H3'
    field_label = models.CharField(max_length=64)
    original_excel_formula = models.CharField(max_length=300)
    formula_expression = models.CharField(max_length=300)
    formula_version = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    updated_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="tput_formulas_updated")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_tput_formula"
        ordering = ["row_index", "column_letter"]

    def __str__(self) -> str:
        return f"{self.formula_id} ({self.excel_cell} v{self.formula_version})"


class TPutFormulaAudit(models.Model):
    """Immutable audit log for T'puts formula edits."""

    audit_id = models.AutoField(primary_key=True)
    formula = models.ForeignKey(TPutFormula, to_field="formula_id", db_column="formula_id", on_delete=models.PROTECT, related_name="audits")
    previous_expression = models.CharField(max_length=300)
    new_expression = models.CharField(max_length=300)
    previous_version = models.PositiveIntegerField()
    new_version = models.PositiveIntegerField()
    changed_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name="tput_formula_audits")
    changed_at = models.DateTimeField(auto_now_add=True)
    change_reason = models.CharField(max_length=300, blank=True, default="")

    class Meta:
        db_table = "reports_tput_formula_audit"
        ordering = ["-changed_at"]


class PortalCellRegistry(models.Model):
    """Universal, globally unique cell ID registry mapped to original Excel coordinates."""

    cell_id = models.CharField(max_length=80, primary_key=True)
    sheet_id = models.CharField(max_length=40, db_index=True)
    sheet_name = models.CharField(max_length=80)
    table_id = models.CharField(max_length=40, db_index=True)
    table_name = models.CharField(max_length=120)
    row_id = models.CharField(max_length=32)
    row_name = models.CharField(max_length=100)
    field_id = models.CharField(max_length=64)
    column_name = models.CharField(max_length=80)
    excel_coordinate = models.CharField(max_length=16, db_index=True)
    cell_type = models.CharField(max_length=24)  # MANUAL, FORMULA, PHD, PROTECTED
    data_source = models.CharField(max_length=80)
    is_editable = models.BooleanField(default=False)
    is_formula_allowed = models.BooleanField(default=False)
    is_protected = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_cell_registry"
        unique_together = [("sheet_id", "table_id", "excel_coordinate")]
        ordering = ["sheet_id", "row_id", "excel_coordinate"]

    def __str__(self) -> str:
        return f"{self.cell_id} ({self.sheet_name}!{self.excel_coordinate})"


class MeasurementMaster(models.Model):
    """Centralized measurement categories (e.g., Mass, Volume, Flow Rate, Density)."""

    measurement_id = models.AutoField(primary_key=True)
    measurement_name = models.CharField(max_length=80, unique=True)
    description = models.CharField(max_length=255, blank=True, default="")
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_measurement_master"
        ordering = ["measurement_name"]

    def __str__(self) -> str:
        return self.measurement_name


class MeasurementUnit(models.Model):
    """Compatible measurement units belonging to a MeasurementMaster category."""

    unit_id = models.AutoField(primary_key=True)
    unit_name = models.CharField(max_length=80)
    unit_symbol = models.CharField(max_length=32)
    description = models.CharField(max_length=255, blank=True, default="")
    measurement = models.ForeignKey(MeasurementMaster, on_delete=models.PROTECT, related_name="units")
    base_unit = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="derived_units")
    conversion_factor = models.FloatField(default=1.0)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_measurement_unit"
        unique_together = [("measurement", "unit_symbol")]
        ordering = ["measurement__measurement_name", "unit_symbol"]

    def __str__(self) -> str:
        return f"{self.unit_symbol} ({self.measurement.measurement_name})"


class ReportingTable(models.Model):
    """Metadata header for dynamic reporting tables (starting with TPUT_MAIN)."""

    table_id = models.CharField(max_length=40, primary_key=True)
    sheet_name = models.CharField(max_length=80)
    table_name = models.CharField(max_length=120)
    data_version = models.PositiveIntegerField(default=1)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_reporting_table"


class TableColumn(models.Model):
    """Dynamic column definitions stored in MySQL without altering physical DB columns."""

    MODE_CHOICES = [("MANUAL", "Manual"), ("FORMULA", "Formula"), ("SOURCE", "Source"), ("PROTECTED", "Protected")]
    TYPE_CHOICES = [("TEXT", "Text"), ("NUMBER", "Number"), ("INTEGER", "Integer"), ("DATE", "Date")]

    column_id = models.AutoField(primary_key=True)
    table = models.ForeignKey(ReportingTable, on_delete=models.CASCADE, related_name="columns")
    col_code = models.CharField(max_length=32)  # 'A'..'O' or 'COL_01'
    field_id = models.CharField(max_length=64)  # 'PROCESS', 'DESIGN_CAP', etc.
    column_name = models.CharField(max_length=80)
    display_order = models.PositiveIntegerField(default=1)
    data_type = models.CharField(max_length=16, choices=TYPE_CHOICES, default="TEXT")
    default_mode = models.CharField(max_length=16, choices=MODE_CHOICES, default="MANUAL")
    measurement = models.ForeignKey(MeasurementMaster, null=True, blank=True, on_delete=models.SET_NULL)
    unit = models.ForeignKey(MeasurementUnit, null=True, blank=True, on_delete=models.SET_NULL)
    is_visible = models.BooleanField(default=True)
    is_required = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_table_column"
        unique_together = [("table", "col_code")]
        ordering = ["display_order", "column_id"]


class TableRow(models.Model):
    """Dynamic row definitions stored in MySQL (supports add/edit/soft-delete)."""

    row_pk = models.AutoField(primary_key=True)
    table = models.ForeignKey(ReportingTable, on_delete=models.CASCADE, related_name="rows")
    row_code = models.CharField(max_length=32)  # 'R03'..'R21', 'R22'...
    row_name = models.CharField(max_length=100)
    display_order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_table_row"
        unique_together = [("table", "row_code")]
        ordering = ["display_order", "row_pk"]


class DynamicCellValue(models.Model):
    """Typed cell storage separating manual, source, override, and formula values with optimistic locking."""

    id = models.AutoField(primary_key=True)
    cell = models.ForeignKey(PortalCellRegistry, on_delete=models.CASCADE, related_name="values")
    report_date = models.DateField(default=date(2026, 12, 7), db_index=True)
    cell_mode = models.CharField(max_length=16, default="MANUAL")  # MANUAL, FORMULA, SOURCE, PROTECTED
    text_value = models.CharField(max_length=255, blank=True, default="")
    numeric_value = models.FloatField(null=True, blank=True)
    formula_result = models.FloatField(null=True, blank=True)
    source_value = models.FloatField(null=True, blank=True)
    is_overridden = models.BooleanField(default=False)
    override_value = models.FloatField(null=True, blank=True)
    version = models.PositiveIntegerField(default=1)
    updated_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reports_cell_value"
        unique_together = [("cell", "report_date")]


class CellTagMapping(models.Model):
    """Many-to-many mapping between PortalCellRegistry cells and MySQL tag_master tags."""

    mapping_id = models.AutoField(primary_key=True)
    cell = models.ForeignKey(PortalCellRegistry, on_delete=models.CASCADE, related_name="tag_mappings")
    tag_id = models.IntegerField(db_index=True)
    tag_name = models.CharField(max_length=150)
    mapping_role = models.CharField(max_length=24, default="PRIMARY")
    sequence_order = models.PositiveIntegerField(default=1)
    aggregation_method = models.CharField(max_length=16, default="AVG")  # AVG, SUM, MIN, MAX, NONE
    unit_override = models.ForeignKey(MeasurementUnit, null=True, blank=True, on_delete=models.SET_NULL)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "reports_cell_tag_mapping"
        ordering = ["sequence_order", "mapping_id"]


class GovernanceAuditLog(models.Model):
    """Immutable audit log for all cell edits, mode switches, schema changes, units & tags."""

    audit_id = models.AutoField(primary_key=True)
    event_type = models.CharField(max_length=32, db_index=True)
    target_id = models.CharField(max_length=120)
    cell_id = models.CharField(max_length=80, blank=True, default="", db_index=True)
    column_id = models.IntegerField(null=True, blank=True)
    row_id = models.IntegerField(null=True, blank=True)
    old_value = models.TextField(blank=True, default="")
    new_value = models.TextField(blank=True, default="")
    formula_version = models.PositiveIntegerField(null=True, blank=True)
    actor = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "reports_governance_audit_log"
        ordering = ["-created_at"]
```

### `reports/urls.py`

```python
"""URL routes for Dynamic Database-Driven T'Put Reporting System."""

from django.urls import path

from reports.views import (
    audit_history_view,
    cell_mode_switch_api,
    cell_registry_search_api,
    cell_tag_mapping_api,
    column_add_view,
    column_delete_view,
    column_update_view,
    compatible_units_api,
    home_view,
    row_add_view,
    row_delete_view,
    tag_management_view,
    tput_formula_preview_api,
    tput_formula_save_api,
    tput_save_view,
    tput_sync_state_api,
    tput_view,
    unit_management_view,
)

app_name = "reports"

urlpatterns = [
    path("", home_view, name="home"),
    path("tput/", tput_view, name="tput"),
    path("tput/save/", tput_save_view, name="tput_save"),
    path("tput/sync-state/", tput_sync_state_api, name="tput_sync_state"),
    path("tput/row/add/", row_add_view, name="row_add"),
    path("tput/row/delete/", row_delete_view, name="row_delete"),
    path("tput/column/add/", column_add_view, name="column_add"),
    path("tput/column/update/", column_update_view, name="column_update"),
    path("tput/column/delete/", column_delete_view, name="column_delete"),
    path("tput/cell/mode/", cell_mode_switch_api, name="cell_mode_switch"),
    path("tput/cell/tags/", cell_tag_mapping_api, name="cell_tag_mapping"),
    path("tput/formula/preview/", tput_formula_preview_api, name="tput_formula_preview"),
    path("tput/formula/save/", tput_formula_save_api, name="tput_formula_save"),
    path("tput/cells/search/", cell_registry_search_api, name="cell_registry_search"),
    path("tput/units/", unit_management_view, name="unit_management"),
    path("tput/units/compatible/", compatible_units_api, name="compatible_units"),
    path("tput/tags/", tag_management_view, name="tag_management"),
    path("tput/audit/", audit_history_view, name="audit_history"),
]
```

### `reports/views.py`

```python
"""Views for Dynamic Database-Driven T'Put Report, Units, Tags, Modes, Audit & Live Sync."""

from datetime import date
import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import redirect, render

from accounts.models import is_portal_admin
from database.mysql_connection import get_mysql_connection
from database.mysql_read_service import fetch_all
from database.mysql_schema_inspector import inspect_mysql_tables
from reports.models import (
    CellTagMapping,
    GovernanceAuditLog,
    MeasurementMaster,
    MeasurementUnit,
    PortalCellRegistry,
    ReportingTable,
    TableColumn,
    TPutFormula,
    TPutFormulaAudit,
)
from reports.services.dynamic_seed_service import ensure_dynamic_tput_seeded
from reports.services.dynamic_tput_service import (
    add_dynamic_column,
    add_dynamic_row,
    create_tag_in_master,
    get_dynamic_tput_table,
    save_dynamic_manual_cells,
    soft_delete_dynamic_column,
    soft_delete_dynamic_row,
    switch_cell_mode,
    update_column_config,
)
from reports.services.tput_formula_engine import preview_tput_formula, save_tput_formula

DEFAULT_REPORT_DATE = date(2026, 12, 7)


@login_required
def home_view(request):
    return render(
        request,
        "reports/home.html",
        {
            "is_admin": is_portal_admin(request.user),
            "tables": inspect_mysql_tables(),
            "active_nav": "home",
        },
    )


@login_required
def tput_view(request):
    """Dynamic database-driven T'Put view (shared layout for User read-only and Admin)."""
    admin_flag = is_portal_admin(request.user)
    table_data = get_dynamic_tput_table(DEFAULT_REPORT_DATE, include_hidden_cols=False)
    all_columns = (
        list(TableColumn.objects.filter(table=table_data["table"], is_active=True).select_related("measurement", "unit").order_by("display_order", "column_id"))
        if admin_flag else []
    )
    measurements = list(MeasurementMaster.objects.filter(is_active=True)) if admin_flag else []
    active_units = list(MeasurementUnit.objects.filter(is_active=True).select_related("measurement")) if admin_flag else []
    active_tags = fetch_all("SELECT tag_id, tag_name, description FROM tag_master WHERE is_active = 1 ORDER BY tag_name") if admin_flag else []

    return render(
        request,
        "reports/tput.html",
        {
            "is_admin": admin_flag,
            "report_date": DEFAULT_REPORT_DATE,
            "table_data": table_data,
            "all_columns": all_columns,
            "measurements": measurements,
            "active_units": active_units,
            "active_tags": active_tags,
            "active_nav": "tput",
        },
    )


@login_required
def tput_save_view(request):
    """Admin-only manual cell save with optimistic locking."""
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Read-only access: only Admin can modify T'Put values.")
    if request.method != "POST":
        return redirect("reports:tput")

    updates = []
    for k, v in request.POST.items():
        if k.startswith("cell__"):
            cid = k[len("cell__"):]
            ver_str = request.POST.get(f"ver__{cid}")
            updates.append({
                "cell_id": cid,
                "value": v,
                "version": int(ver_str) if ver_str and ver_str.isdigit() else None,
            })

    res = save_dynamic_manual_cells(report_date=DEFAULT_REPORT_DATE, updates=updates, user=request.user)
    if res.get("conflict"):
        messages.error(request, res["error"])
        return HttpResponse(res["error"], status=409)
    if res.get("count"):
        messages.success(request, f"Saved {res['count']} cell change(s) in MySQL.")
    else:
        messages.info(request, "No changes detected.")
    return redirect("reports:tput")


@login_required
def tput_sync_state_api(request):
    """Live synchronization endpoint returning current ReportingTable.data_version."""
    tbl = ReportingTable.objects.filter(table_id="TPUT_MAIN").first()
    return JsonResponse({"data_version": tbl.data_version if tbl else 1})


@login_required
def row_add_view(request):
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Admin required.")
    if request.method == "POST":
        rname = (request.POST.get("row_name") or "").strip()
        if rname:
            add_dynamic_row(report_date=DEFAULT_REPORT_DATE, row_name=rname, user=request.user)
            messages.success(request, f"Added row '{rname}' with permanent Cell IDs.")
    return redirect("reports:tput")


@login_required
def row_delete_view(request):
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Admin required.")
    if request.method == "POST":
        res = soft_delete_dynamic_row(row_pk=int(request.POST.get("row_pk", 0)), user=request.user)
        if res["ok"]:
            messages.success(request, "Row soft-deleted.")
        else:
            messages.error(request, res["error"])
    return redirect("reports:tput")


@login_required
def column_add_view(request):
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Admin required.")
    if request.method == "POST":
        mid = request.POST.get("measurement_id")
        uid = request.POST.get("unit_id")
        res = add_dynamic_column(
            report_date=DEFAULT_REPORT_DATE,
            column_name=request.POST.get("column_name") or "New Column",
            data_type=request.POST.get("data_type") or "NUMBER",
            default_mode=request.POST.get("default_mode") or "MANUAL",
            measurement_id=int(mid) if mid and mid.isdigit() else None,
            unit_id=int(uid) if uid and uid.isdigit() else None,
            is_required=bool(request.POST.get("is_required")),
            user=request.user,
        )
        if res["ok"]:
            messages.success(request, f"Added column '{res['column'].column_name}' and generated Cell IDs.")
        else:
            messages.error(request, res["error"])
    return redirect("reports:tput")


@login_required
def column_update_view(request):
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Admin required.")
    if request.method == "POST":
        mid = request.POST.get("measurement_id")
        uid = request.POST.get("unit_id")
        res = update_column_config(
            column_id=int(request.POST.get("column_id", 0)),
            column_name=request.POST.get("column_name") or "",
            display_order=int(request.POST.get("display_order", 1)),
            is_visible=bool(request.POST.get("is_visible")),
            measurement_id=int(mid) if mid and mid.isdigit() else None,
            unit_id=int(uid) if uid and uid.isdigit() else None,
            user=request.user,
        )
        if res["ok"]:
            messages.success(request, "Updated column configuration.")
        else:
            messages.error(request, res["error"])
    return redirect("reports:tput")


@login_required
def column_delete_view(request):
    if not is_portal_admin(request.user):
        return HttpResponseForbidden("Admin required.")
    if request.method == "POST":
        res = soft_delete_dynamic_column(column_id=int(request.POST.get("column_id", 0)), user=request.user)
        if res["ok"]:
            messages.success(request, "Column soft-deleted.")
        else:
            messages.error(request, res["error"])
    return redirect("reports:tput")


@login_required
def cell_mode_switch_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)
    p = json.loads(request.body.decode("utf-8"))
    res = switch_cell_mode(
        report_date=DEFAULT_REPORT_DATE,
        cell_id=(p.get("cell_id") or "").strip(),
        new_mode=(p.get("new_mode") or "").strip(),
        user=request.user,
        confirmed=bool(p.get("confirmed", False)),
        change_reason=(p.get("change_reason") or "").strip(),
    )
    return JsonResponse(res, status=200 if res.get("ok") else 400)


@login_required
def cell_tag_mapping_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)

    p = json.loads(request.body.decode("utf-8"))
    action = p.get("action")
    cid = (p.get("cell_id") or "").strip()
    reg = PortalCellRegistry.objects.filter(cell_id=cid).first()
    if not reg:
        return JsonResponse({"ok": False, "error": "Cell not found."}, status=404)

    if action == "add":
        tag_id = int(p.get("tag_id"))
        tm = fetch_all("SELECT tag_id, tag_name, is_active FROM tag_master WHERE tag_id = %s", [tag_id])
        if not tm or not tm[0]["is_active"]:
            return JsonResponse({"ok": False, "error": "Tag is inactive or does not exist."}, status=400)
        seq = CellTagMapping.objects.filter(cell=reg, is_active=True).count() + 1
        CellTagMapping.objects.create(
            cell=reg,
            tag_id=tag_id,
            tag_name=tm[0]["tag_name"],
            mapping_role=p.get("role") or "COMPONENT",
            sequence_order=seq,
            aggregation_method=p.get("aggregation") or "NONE",
            is_active=True,
            created_by=request.user,
        )
        GovernanceAuditLog.objects.create(
            event_type="TAG_MAP", target_id=cid, cell_id=cid, new_value=f"ADD {tm[0]['tag_name']}", actor=request.user
        )
    elif action == "remove":
        mid = int(p.get("mapping_id"))
        m = CellTagMapping.objects.filter(mapping_id=mid, cell=reg).first()
        if m:
            m.is_active = False
            m.save(update_fields=["is_active"])
            GovernanceAuditLog.objects.create(
                event_type="TAG_MAP", target_id=cid, cell_id=cid, old_value=m.tag_name, new_value="REMOVED", actor=request.user
            )
    elif action == "reorder":
        order_ids = p.get("mapping_ids") or []
        for idx, mid in enumerate(order_ids, 1):
            CellTagMapping.objects.filter(mapping_id=mid, cell=reg).update(sequence_order=idx)

    ReportingTable.objects.filter(table_id="TPUT_MAIN").update(data_version=ReportingTable.objects.get(table_id="TPUT_MAIN").data_version + 1)
    tags = [
        {"mapping_id": m.mapping_id, "tag_id": m.tag_id, "tag_name": m.tag_name, "role": m.mapping_role, "order": m.sequence_order, "aggregation": m.aggregation_method}
        for m in CellTagMapping.objects.filter(cell=reg, is_active=True).order_by("sequence_order", "mapping_id")
    ]
    return JsonResponse({"ok": True, "tags": tags})


def _get_dynamic_base_cells(report_date: date) -> dict:
    td = get_dynamic_tput_table(report_date, include_hidden_cols=True)
    base = {}
    for row in td["rows"]:
        for c in row["cells"]:
            meta = td["cell_meta_map"][c["cell_id"]]
            val = c["display"]
            if c["is_numeric"] and val != "":
                try:
                    val = float(str(val).replace(",", ""))
                except ValueError:
                    pass
            base[c["cell_id"]] = val
            if meta.get("excel_cell"):
                base[meta["excel_cell"]] = val
    return base


@login_required
def tput_formula_preview_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"valid": False, "errors": ["Forbidden"]}, status=403)
    if request.method != "POST":
        return JsonResponse({"valid": False, "errors": ["POST required"]}, status=405)
    payload = json.loads(request.body.decode("utf-8"))
    base = _get_dynamic_base_cells(DEFAULT_REPORT_DATE)
    res = preview_tput_formula(
        formula_id=(payload.get("formula_id") or "").strip(),
        proposed_expression=payload.get("formula_expression") or "",
        base_cells=base,
    )
    return JsonResponse(res, status=200 if res.get("valid") else 400)


@login_required
def tput_formula_save_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"saved": False, "errors": ["Forbidden"]}, status=403)
    if request.method != "POST":
        return JsonResponse({"saved": False, "errors": ["POST required"]}, status=405)
    payload = json.loads(request.body.decode("utf-8"))
    base = _get_dynamic_base_cells(DEFAULT_REPORT_DATE)
    res = save_tput_formula(
        formula_id=(payload.get("formula_id") or "").strip(),
        proposed_expression=payload.get("formula_expression") or "",
        change_reason=(payload.get("change_reason") or "").strip(),
        base_cells=base,
        user=request.user,
    )
    return JsonResponse(res, status=200 if res.get("saved") else 400)


@login_required
def cell_registry_search_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"error": "Forbidden"}, status=403)
    from reports.services.cell_registry_service import search_cell_registry

    return JsonResponse({"results": search_cell_registry(request.GET.get("q") or "", limit=25)})


@login_required
@user_passes_test(is_portal_admin, login_url="/")
def unit_management_view(request):
    """Dedicated Unit & Measurement Management page."""
    ensure_dynamic_tput_seeded(DEFAULT_REPORT_DATE)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create_unit":
            meas = MeasurementMaster.objects.filter(measurement_id=request.POST.get("measurement_id"), is_active=True).first()
            uname = (request.POST.get("unit_name") or "").strip()
            usym = (request.POST.get("unit_symbol") or "").strip()
            cf = float(request.POST.get("conversion_factor") or 1.0)
            if not meas or not uname or not usym:
                messages.error(request, "Measurement category, unit name, and symbol are required.")
            elif MeasurementUnit.objects.filter(measurement=meas, unit_symbol=usym).exists():
                messages.error(request, f"Unit '{usym}' already exists in '{meas.measurement_name}'.")
            else:
                u = MeasurementUnit.objects.create(
                    measurement=meas, unit_name=uname, unit_symbol=usym, conversion_factor=cf, is_active=True, created_by=request.user
                )
                GovernanceAuditLog.objects.create(
                    event_type="UNIT_CREATE", target_id=usym, new_value=f"{uname} ({meas.measurement_name})", actor=request.user
                )
                messages.success(request, f"Created unit '{u.unit_symbol}'.")
        elif action == "toggle_unit":
            u = MeasurementUnit.objects.filter(unit_id=request.POST.get("unit_id")).first()
            if u:
                u.is_active = not u.is_active
                u.save(update_fields=["is_active", "updated_at"])
                messages.success(request, f"Updated '{u.unit_symbol}' active={u.is_active}.")
        return redirect("reports:unit_management")

    return render(
        request,
        "reports/unit_management.html",
        {
            "is_admin": True,
            "measurements": MeasurementMaster.objects.all(),
            "units": MeasurementUnit.objects.select_related("measurement").all(),
            "active_nav": "unit_management",
        },
    )


@login_required
def compatible_units_api(request):
    if not is_portal_admin(request.user):
        return JsonResponse({"error": "Forbidden"}, status=403)
    mid = request.GET.get("measurement_id")
    qs = MeasurementUnit.objects.filter(is_active=True)
    if mid and mid.isdigit():
        qs = qs.filter(measurement_id=int(mid))
    return JsonResponse({"units": [{"unit_id": u.unit_id, "unit_symbol": u.unit_symbol, "unit_name": u.unit_name} for u in qs]})


@login_required
@user_passes_test(is_portal_admin, login_url="/")
def tag_management_view(request):
    """Dedicated Tag Management page backed by MySQL tag_master."""
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create_tag":
            uid = request.POST.get("unit_id")
            res = create_tag_in_master(
                tag_name=request.POST.get("tag_name") or "",
                description=request.POST.get("description") or "",
                unit_id=int(uid) if uid and uid.isdigit() else None,
                tag_type=request.POST.get("tag_type") or "PHYSICAL",
                user=request.user,
            )
            if res["ok"]:
                messages.success(request, f"Created tag '{res['tag_name']}' (tag_id={res['tag_id']}).")
            else:
                messages.error(request, res["error"])
        elif action == "toggle_tag":
            tid = int(request.POST.get("tag_id", 0))
            with get_mysql_connection() as conn:
                cur = conn.cursor()
                cur.execute("UPDATE tag_master SET is_active = NOT COALESCE(is_active, 1) WHERE tag_id = %s", (tid,))
                conn.commit()
                cur.close()
            messages.success(request, f"Toggled active status for tag_id={tid}.")
        return redirect("reports:tag_management")

    tags = fetch_all(
        "SELECT tm.tag_id, tm.tag_name, tm.description, tm.tag_type, tm.source_sheet, tm.is_active, um.unit_name "
        "FROM tag_master tm LEFT JOIN unit_master um ON um.unit_id = tm.unit_id ORDER BY tm.tag_id DESC LIMIT 120"
    )
    iocl_units = fetch_all("SELECT unit_id, unit_name FROM unit_master ORDER BY unit_name")
    return render(
        request,
        "reports/tag_management.html",
        {"is_admin": True, "tags": tags, "iocl_units": iocl_units, "active_nav": "tag_management"},
    )


@login_required
@user_passes_test(is_portal_admin, login_url="/")
def audit_history_view(request):
    """Dedicated Audit & Change History page."""
    gov_logs = GovernanceAuditLog.objects.select_related("actor").all()[:150]
    formula_logs = TPutFormulaAudit.objects.select_related("changed_by", "formula").all()[:100]
    return render(
        request,
        "reports/audit_history.html",
        {"is_admin": True, "gov_logs": gov_logs, "formula_logs": formula_logs, "active_nav": "audit_history"},
    )
```

### `reports/services/tput_formula_engine.py`

```python
"""Safe, MySQL-driven formula parser, global [CELL_ID] & range resolver, preview & save engine."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
import math
import re
from typing import Any

from django.contrib.auth.models import User
from django.db import transaction
import openpyxl
from openpyxl.utils import column_index_from_string, get_column_letter

from reports.models import (
    GovernanceAuditLog,
    PortalCellRegistry,
    ReportingTable,
    TableColumn,
    TableRow,
    TPutFormula,
    TPutFormulaAudit,
)
from reports.services.cell_registry_service import get_tput_registry_maps
from reports.services.tput_service import WORKBOOK_PATH

ALLOWED_FUNCTIONS = {
    "SUM", "AVERAGE", "AVG", "MIN", "MAX", "COUNT",
    "IF", "AND", "OR", "NOT", "SUMIF", "COUNTIF",
    "ROUND", "ABS", "SQRT", "IFERROR", "ISBLANK",
}


class FormulaError(ValueError):
    """Raised on formula syntax, missing reference, type mismatch, cycle, or arithmetic error."""


@dataclass
class _Tok:
    kind: str  # NUM, STR, REF, CID, RANGE_REF, RANGE_CID, FUNC, OP, LPAREN, RPAREN, COMMA, EOF
    val: Any


_TOK_RE = re.compile(
    r"(?P<SPACE>\s+)"
    r"|(?P<STR>\"[^\"]*\")"
    r"|(?P<RANGE_CID>\[[A-Za-z0-9_]+\]\s*:\s*\[[A-Za-z0-9_]+\])"
    r"|(?P<CID>\[[A-Za-z0-9_]+\])"
    r"|(?P<RANGE_REF>\$?[A-Z]{1,2}\$?\d+\s*:\s*\$?[A-Z]{1,2}\$?\d+)"
    r"|(?P<REF>\$?[A-Z]{1,2}\$?\d+(?!\s*\())"
    r"|(?P<NUM>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)"
    r"|(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<OP2><=|>=|<>)"
    r"|(?P<OP>[+\-*/^=<>])"
    r"|(?P<LPAREN>\()"
    r"|(?P<RPAREN>\))"
    r"|(?P<COMMA>,)"
)


def _norm_ref(ref: str) -> str:
    return ref.replace("$", "").strip().upper()


def parse_tput_formula(expr: str) -> tuple[tuple, list[str], list[str]]:
    """Parse an Excel or [CELL_ID] formula safely (no eval/exec).

    Returns (ast, coord_refs, cell_id_refs).
    """
    s = (expr or "").strip()
    if not s:
        raise FormulaError("Formula expression cannot be empty.")
    if s.startswith("="):
        s = s[1:].strip()
    if s.startswith("+") and len(s) > 1 and not s[1].isdigit():
        s = s[1:].strip()

    tokens: list[_Tok] = []
    pos = 0
    while pos < len(s):
        m = _TOK_RE.match(s, pos)
        if not m:
            raise FormulaError(f"Unsupported or invalid syntax at '{s[pos:]}'")
        kind = m.lastgroup
        txt = m.group(0)
        pos = m.end()
        if kind == "SPACE":
            continue
        if kind == "NUM":
            tokens.append(_Tok("NUM", float(txt)))
        elif kind == "STR":
            tokens.append(_Tok("STR", txt[1:-1]))
        elif kind == "RANGE_CID":
            a, b = [p.strip()[1:-1].upper() for p in txt.split(":", 1)]
            tokens.append(_Tok("RANGE_CID", (a, b)))
        elif kind == "CID":
            tokens.append(_Tok("CID", txt[1:-1].upper()))
        elif kind == "RANGE_REF":
            a, b = [_norm_ref(p) for p in txt.split(":", 1)]
            tokens.append(_Tok("RANGE_REF", (a, b)))
        elif kind == "REF":
            tokens.append(_Tok("REF", _norm_ref(txt)))
        elif kind == "IDENT":
            up = txt.upper()
            if up not in ALLOWED_FUNCTIONS:
                raise FormulaError(f"Unsupported function '{txt}'")
            tokens.append(_Tok("FUNC", up))
        elif kind in ("OP", "OP2"):
            tokens.append(_Tok("OP", txt))
        else:
            tokens.append(_Tok(kind, txt))
    tokens.append(_Tok("EOF", None))

    idx = 0
    coord_refs: list[str] = []
    cid_refs: list[str] = []

    def peek() -> _Tok:
        return tokens[idx]

    def consume(k: str | None = None) -> _Tok:
        nonlocal idx
        t = tokens[idx]
        if k and t.kind != k:
            raise FormulaError(f"Expected {k}, got {t.kind} ({t.val})")
        idx += 1
        return t

    def p_cmp() -> tuple:
        node = p_add()
        while peek().kind == "OP" and peek().val in ("=", "<>", "<", "<=", ">", ">="):
            op = consume("OP").val
            node = ("BIN", op, node, p_add())
        return node

    def p_add() -> tuple:
        node = p_mul()
        while peek().kind == "OP" and peek().val in ("+", "-"):
            op = consume("OP").val
            node = ("BIN", op, node, p_mul())
        return node

    def p_mul() -> tuple:
        node = p_pow()
        while peek().kind == "OP" and peek().val in ("*", "/"):
            op = consume("OP").val
            node = ("BIN", op, node, p_pow())
        return node

    def p_pow() -> tuple:
        node = p_un()
        if peek().kind == "OP" and peek().val == "^":
            consume("OP")
            return ("BIN", "^", node, p_pow())
        return node

    def p_un() -> tuple:
        if peek().kind == "OP" and peek().val in ("+", "-"):
            return ("UN", consume("OP").val, p_un())
        return p_prim()

    def p_prim() -> tuple:
        t = peek()
        if t.kind == "NUM":
            consume()
            return ("NUM", t.val)
        if t.kind == "STR":
            consume()
            return ("STR", t.val)
        if t.kind == "REF":
            r = consume().val
            if r not in coord_refs:
                coord_refs.append(r)
            return ("REF", r)
        if t.kind == "CID":
            cid = consume().val
            if cid not in cid_refs:
                cid_refs.append(cid)
            return ("CID", cid)
        if t.kind == "RANGE_REF":
            a, b = consume().val
            return ("RANGE_REF", a, b)
        if t.kind == "RANGE_CID":
            a, b = consume().val
            return ("RANGE_CID", a, b)
        if t.kind == "FUNC":
            fn = consume("FUNC").val
            consume("LPAREN")
            args: list[tuple] = []
            if peek().kind != "RPAREN":
                args.append(p_cmp())
                while peek().kind == "COMMA":
                    consume("COMMA")
                    args.append(p_cmp())
            consume("RPAREN")
            return ("CALL", fn, args)
        if t.kind == "LPAREN":
            consume("LPAREN")
            n = p_cmp()
            consume("RPAREN")
            return n
        raise FormulaError(f"Unexpected token: {t.val}")

    ast = p_cmp()
    if peek().kind != "EOF":
        raise FormulaError(f"Unexpected trailing token: {peek().val}")
    return ast, coord_refs, cid_refs


def ensure_tput_formulas_seeded() -> int:
    """Seed T'puts formula cells (H, L, O) from original Excel workbook into MySQL if empty."""
    if TPutFormula.objects.exists():
        return TPutFormula.objects.count()

    wb = openpyxl.load_workbook(WORKBOOK_PATH, data_only=False, read_only=True)
    ws = wb["T'puts"]
    headers = {
        8: str(ws.cell(2, 8).value or "T'PUT/DAY").strip(),
        12: str(ws.cell(2, 12).value or "Utilized Capacity").strip(),
        15: str(ws.cell(2, 15).value or "T'put (MT/DAY)").strip(),
    }
    col_letters = {8: "H", 12: "L", 15: "O"}
    objs = []
    for r_idx in range(3, 22):
        for c_idx in (8, 12, 15):
            raw = ws.cell(r_idx, c_idx).value
            if isinstance(raw, str) and raw.startswith("="):
                col_l = col_letters[c_idx]
                coord = f"{col_l}{r_idx}"
                objs.append(
                    TPutFormula(
                        formula_id=f"FRM_TPUT_R{r_idx:02d}_{col_l}",
                        row_index=r_idx,
                        column_letter=col_l,
                        excel_cell=coord,
                        field_label=headers[c_idx],
                        original_excel_formula=raw,
                        formula_expression=raw,
                        formula_version=1,
                        is_active=True,
                    )
                )
    wb.close()
    TPutFormula.objects.bulk_create(objs)
    return len(objs)


def _to_float_strict(v: Any, ref_label: str) -> float | None:
    if v is None or v == "":
        return None
    if isinstance(v, bool):
        raise FormulaError(f"Type error: '{ref_label}' is boolean, expected numeric.")
    try:
        return float(v)
    except (TypeError, ValueError):
        raise FormulaError(f"Type error: '{ref_label}' has non-numeric value '{v}'.")


def _expand_coord_range(a: str, b: str) -> list[str]:
    m1 = re.match(r"([A-Z]+)(\d+)", a)
    m2 = re.match(r"([A-Z]+)(\d+)", b)
    if not m1 or not m2:
        return []
    c1, r1 = column_index_from_string(m1.group(1)), int(m1.group(2))
    c2, r2 = column_index_from_string(m2.group(1)), int(m2.group(2))
    return [
        f"{get_column_letter(ci)}{ri}"
        for ri in range(min(r1, r2), max(r1, r2) + 1)
        for ci in range(min(c1, c2), max(c1, c2) + 1)
    ]


def _expand_cid_range(cid_a: str, cid_b: str, cid_to_coord: dict[str, str]) -> list[str]:
    """Expand [CELL_A]:[CELL_B] using registered Excel coords or dynamic row/col grid."""
    if cid_a in cid_to_coord and cid_b in cid_to_coord:
        ca, cb = cid_to_coord[cid_a], cid_to_coord[cid_b]
        if re.match(r"^[A-Z]{1,2}\d+$", ca) and re.match(r"^[A-Z]{1,2}\d+$", cb):
            return _expand_coord_range(ca, cb)

    # Fallback: expand over active TableRow / TableColumn order
    ra = PortalCellRegistry.objects.filter(cell_id=cid_a).first()
    rb = PortalCellRegistry.objects.filter(cell_id=cid_b).first()
    if not ra or not rb:
        raise FormulaError(f"Missing range reference: [{cid_a}]:[{cid_b}]")
    rows = list(TableRow.objects.filter(table_id="TPUT_MAIN", is_active=True).order_by("display_order").values_list("row_code", flat=True))
    cols = list(TableColumn.objects.filter(table_id="TPUT_MAIN", is_active=True).order_by("display_order").values_list("field_id", flat=True))
    if ra.row_id not in rows or rb.row_id not in rows or ra.field_id not in cols or rb.field_id not in cols:
        return [cid_a, cid_b]
    r1, r2 = rows.index(ra.row_id), rows.index(rb.row_id)
    c1, c2 = cols.index(ra.field_id), cols.index(rb.field_id)
    out = []
    for ri in range(min(r1, r2), max(r1, r2) + 1):
        for ci in range(min(c1, c2), max(c1, c2) + 1):
            out.append(f"TPUT_{rows[ri]}_{cols[ci]}")
    return out


def _matches_criteria(val: Any, criteria: Any) -> bool:
    if isinstance(criteria, str):
        c = criteria.strip()
        for op in ("<=", ">=", "<>", "<", ">", "="):
            if c.startswith(op):
                rhs = c[len(op):].strip()
                try:
                    lv = float(val)
                    rv = float(rhs)
                    return {"<=": lv <= rv, ">=": lv >= rv, "<>": lv != rv, "<": lv < rv, ">": lv > rv, "=": lv == rv}[op]
                except (TypeError, ValueError):
                    return str(val) == rhs if op == "=" else (str(val) != rhs if op == "<>" else False)
        return str(val) == c
    return val == criteria


def _eval_ast(node: tuple, lookup_coord, lookup_cid, cid_to_coord: dict[str, str]) -> Any:
    kind = node[0]
    if kind == "NUM":
        return node[1]
    if kind == "STR":
        return node[1]
    if kind == "REF":
        return lookup_coord(node[1])
    if kind == "CID":
        return lookup_cid(node[1])
    if kind == "RANGE_REF":
        return [lookup_coord(c) for c in _expand_coord_range(node[1], node[2])]
    if kind == "RANGE_CID":
        items = _expand_cid_range(node[1], node[2], cid_to_coord)
        return [lookup_coord(x) if re.match(r"^[A-Z]{1,2}\d+$", x) else lookup_cid(x) for x in items]
    if kind == "UN":
        v = _to_float_strict(_eval_ast(node[2], lookup_coord, lookup_cid, cid_to_coord), "unary")
        if v is None:
            return None
        return -v if node[1] == "-" else v
    if kind == "BIN":
        op = node[1]
        lv_raw = _eval_ast(node[2], lookup_coord, lookup_cid, cid_to_coord)
        rv_raw = _eval_ast(node[3], lookup_coord, lookup_cid, cid_to_coord)
        if op in ("=", "<>", "<", "<=", ">", ">="):
            if lv_raw is None or rv_raw is None:
                return False
            if op == "=":
                return lv_raw == rv_raw
            if op == "<>":
                return lv_raw != rv_raw
            lf = _to_float_strict(lv_raw, "lhs")
            rf = _to_float_strict(rv_raw, "rhs")
            if lf is None or rf is None:
                return False
            return {"<": lf < rf, "<=": lf <= rf, ">": lf > rf, ">=": lf >= rf}[op]

        lv = _to_float_strict(lv_raw, "lhs")
        rv = _to_float_strict(rv_raw, "rhs")
        if lv is None or rv is None:
            return None
        if op == "+":
            return lv + rv
        if op == "-":
            return lv - rv
        if op == "*":
            return lv * rv
        if op == "/":
            if rv == 0.0:
                raise FormulaError("Division by zero")
            return lv / rv
        if op == "^":
            return lv ** rv

    if kind == "CALL":
        fn, args = node[1], node[2]
        if fn == "IFERROR":
            if len(args) < 2:
                raise FormulaError("IFERROR requires 2 arguments")
            try:
                return _eval_ast(args[0], lookup_coord, lookup_cid, cid_to_coord)
            except FormulaError:
                return _eval_ast(args[1], lookup_coord, lookup_cid, cid_to_coord)
        if fn == "ISBLANK":
            v = _eval_ast(args[0], lookup_coord, lookup_cid, cid_to_coord)
            return v is None or v == ""
        if fn == "IF":
            cond = _eval_ast(args[0], lookup_coord, lookup_cid, cid_to_coord)
            if cond:
                return _eval_ast(args[1], lookup_coord, lookup_cid, cid_to_coord)
            return _eval_ast(args[2], lookup_coord, lookup_cid, cid_to_coord) if len(args) >= 3 else 0.0
        if fn == "AND":
            return all(bool(_eval_ast(a, lookup_coord, lookup_cid, cid_to_coord)) for a in args)
        if fn == "OR":
            return any(bool(_eval_ast(a, lookup_coord, lookup_cid, cid_to_coord)) for a in args)
        if fn == "NOT":
            return not bool(_eval_ast(args[0], lookup_coord, lookup_cid, cid_to_coord))
        if fn in ("SUMIF", "COUNTIF"):
            rng_vals = _eval_ast(args[0], lookup_coord, lookup_cid, cid_to_coord)
            crit = _eval_ast(args[1], lookup_coord, lookup_cid, cid_to_coord)
            sum_vals = _eval_ast(args[2], lookup_coord, lookup_cid, cid_to_coord) if (fn == "SUMIF" and len(args) >= 3) else rng_vals
            if not isinstance(rng_vals, list):
                rng_vals = [rng_vals]
            if not isinstance(sum_vals, list):
                sum_vals = [sum_vals]
            matched = []
            for idx_i, rv_i in enumerate(rng_vals):
                if rv_i is not None and _matches_criteria(rv_i, crit):
                    if fn == "COUNTIF":
                        matched.append(1.0)
                    elif idx_i < len(sum_vals) and sum_vals[idx_i] is not None:
                        matched.append(_to_float_strict(sum_vals[idx_i], "SUMIF"))
            return float(sum(x for x in matched if x is not None))

        flat: list[float] = []
        for a in args:
            val = _eval_ast(a, lookup_coord, lookup_cid, cid_to_coord)
            items = val if isinstance(val, list) else [val]
            for it in items:
                if it is not None and it != "":
                    flat.append(_to_float_strict(it, fn))

        if fn == "SUM":
            return sum(flat) if flat else None
        if fn in ("AVERAGE", "AVG"):
            return (sum(flat) / len(flat)) if flat else None
        if fn == "MIN":
            return min(flat) if flat else None
        if fn == "MAX":
            return max(flat) if flat else None
        if fn == "COUNT":
            return float(len(flat))
        if fn == "ABS":
            return abs(flat[0]) if flat else None
        if fn == "SQRT":
            if not flat:
                return None
            if flat[0] < 0:
                raise FormulaError("SQRT of negative number")
            return math.sqrt(flat[0])
        if fn == "ROUND":
            if not args:
                return None
            v = _to_float_strict(_eval_ast(args[0], lookup_coord, lookup_cid, cid_to_coord), "ROUND")
            d = int(_to_float_strict(_eval_ast(args[1], lookup_coord, lookup_cid, cid_to_coord), "ROUND_DIGITS") or 0) if len(args) > 1 else 0
            return round(v, d) if v is not None else None

    raise FormulaError("Invalid AST")


def _extract_deps(ast: tuple, c_refs: list[str], cid_refs: list[str], cid_to_coord: dict[str, str], ext_vals: dict[str, Any]) -> list[str]:
    all_deps: list[str] = list(c_refs)
    for cid in cid_refs:
        mapped = cid_to_coord.get(cid)
        if mapped:
            if mapped not in all_deps:
                all_deps.append(mapped)
        elif cid not in ext_vals and not PortalCellRegistry.objects.filter(cell_id=cid).exists():
            raise FormulaError(f"Missing reference: [{cid}] is not registered.")
        else:
            all_deps.append(f"[{cid}]")

    # Also walk RANGE_REF and RANGE_CID nodes for dependency graph
    def _walk_rng(n: Any):
        if not isinstance(n, tuple):
            return
        if n[0] == "RANGE_REF":
            for c in _expand_coord_range(n[1], n[2]):
                if c not in all_deps:
                    all_deps.append(c)
        elif n[0] == "RANGE_CID":
            for item in _expand_cid_range(n[1], n[2], cid_to_coord):
                if item not in all_deps:
                    all_deps.append(item)
        else:
            for ch in n[1:]:
                if isinstance(ch, list):
                    for s in ch:
                        _walk_rng(s)
                elif isinstance(ch, tuple):
                    _walk_rng(ch)

    _walk_rng(ast)
    return all_deps


@lru_cache(maxsize=1)
def _get_cached_tput_formulas() -> tuple[dict[str, TPutFormula], dict[str, tuple], dict[str, list[str]], dict[str, list[str]], dict[str, str]]:
    ensure_tput_formulas_seeded()
    _, cid_to_coord, _ = get_tput_registry_maps()
    formulas = {f.excel_cell: f for f in TPutFormula.objects.filter(is_active=True)}
    ast_map: dict[str, tuple] = {}
    upstream: dict[str, list[str]] = {}
    downstream: dict[str, list[str]] = defaultdict(list)
    errors: dict[str, str] = {}

    for coord, fm in formulas.items():
        try:
            ast, c_refs, cid_refs = parse_tput_formula(fm.formula_expression)
            all_deps = _extract_deps(ast, c_refs, cid_refs, cid_to_coord, {})
            ast_map[coord] = ast
            upstream[coord] = all_deps
            for r in all_deps:
                if coord not in downstream[r]:
                    downstream[r].append(coord)
        except FormulaError as exc:
            errors[coord] = str(exc)
            upstream[coord] = []

    return formulas, ast_map, upstream, dict(downstream), errors


def evaluate_tput_graph(
    base_cells: dict[str, Any],
    override_formula: tuple[str, str] | None = None,
    external_cell_values: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate all active TPutFormula rows using cached ASTs & dependency graph."""
    _, cid_to_coord, _ = get_tput_registry_maps()
    ext_vals = external_cell_values or {}

    formulas, c_ast, c_up, c_down, c_err = _get_cached_tput_formulas()
    expr_map = {coord: f.formula_expression for coord, f in formulas.items()}

    if override_formula is None and not ext_vals:
        ast_map = c_ast
        upstream = c_up
        downstream = c_down
        errors = dict(c_err)
    else:
        ast_map = dict(c_ast)
        upstream = {k: list(v) for k, v in c_up.items()}
        downstream = defaultdict(list, {k: list(v) for k, v in c_down.items()})
        errors = dict(c_err)
        if override_formula:
            ov_coord, ov_expr = override_formula
            expr_map[ov_coord] = ov_expr
            errors.pop(ov_coord, None)
            try:
                ast, c_refs, cid_refs = parse_tput_formula(ov_expr)
                all_deps = _extract_deps(ast, c_refs, cid_refs, cid_to_coord, ext_vals)
                ast_map[ov_coord] = ast
                upstream[ov_coord] = all_deps
                for r in all_deps:
                    if ov_coord not in downstream[r]:
                        downstream[r].append(ov_coord)
            except FormulaError as exc:
                errors[ov_coord] = str(exc)
                ast_map.pop(ov_coord, None)
                upstream[ov_coord] = []

    memo: dict[str, Any] = {}
    visiting: set[str] = set()

    def _lookup_coord(coord: str) -> Any:
        if coord in memo:
            return memo[coord]
        if coord in visiting:
            raise FormulaError(f"Circular dependency involving {coord}")
        if coord in ast_map:
            visiting.add(coord)
            try:
                val = _eval_ast(ast_map[coord], _lookup_coord, _lookup_cid, cid_to_coord)
                memo[coord] = val
                return val
            except FormulaError as exc:
                errors[coord] = str(exc)
                memo[coord] = None
                return None
            finally:
                visiting.discard(coord)
        return base_cells.get(coord)

    def _lookup_cid(cid: str) -> Any:
        if cid in cid_to_coord:
            return _lookup_coord(cid_to_coord[cid])
        if cid in base_cells:
            return base_cells[cid]
        if cid in ext_vals:
            return ext_vals[cid]
        raise FormulaError(f"Missing reference: [{cid}] has no registered value.")

    for coord in expr_map:
        if coord not in memo and coord not in errors:
            _lookup_coord(coord)

    missing_inputs: dict[str, list[str]] = {}
    for coord, refs in upstream.items():
        if memo.get(coord) is None and coord not in errors:
            miss = []
            for r in refs:
                if r.startswith("["):
                    cid = r[1:-1]
                    if ext_vals.get(cid) is None and base_cells.get(cid) is None:
                        miss.append(r)
                else:
                    v = memo.get(r) if r in expr_map else base_cells.get(r)
                    if v is None or v == "":
                        miss.append(r)
            if miss:
                missing_inputs[coord] = miss

    return {
        "values": memo,
        "errors": errors,
        "missing_inputs": missing_inputs,
        "upstream": upstream,
        "downstream": dict(downstream),
        "formulas": formulas,
    }


def _find_cycle(start_coord: str, upstream: dict[str, list[str]]) -> list[str] | None:
    visiting: set[str] = set()
    path: list[str] = []

    def _dfs(node: str) -> list[str] | None:
        if node in visiting:
            return path[path.index(node):] + [node]
        visiting.add(node)
        path.append(node)
        for dep in upstream.get(node, []):
            cyc = _dfs(dep)
            if cyc:
                return cyc
        path.pop()
        visiting.remove(node)
        return None

    return _dfs(start_coord)


def preview_tput_formula(
    *,
    formula_id: str,
    proposed_expression: str,
    base_cells: dict[str, Any],
    external_cell_values: dict[str, Any] | None = None,
) -> dict[str, Any]:
    ensure_tput_formulas_seeded()
    _, cid_to_coord, _ = get_tput_registry_maps()
    fm = TPutFormula.objects.filter(formula_id=formula_id).first()
    if not fm:
        return {"valid": False, "errors": [f"Formula {formula_id} not found."]}

    try:
        _, c_refs, cid_refs = parse_tput_formula(proposed_expression)
    except FormulaError as exc:
        return {"valid": False, "errors": [str(exc)], "previous_formula": fm.formula_expression}

    prev_res = evaluate_tput_graph(base_cells, external_cell_values=external_cell_values)
    new_res = evaluate_tput_graph(
        base_cells,
        override_formula=(fm.excel_cell, proposed_expression),
        external_cell_values=external_cell_values,
    )

    cyc = _find_cycle(fm.excel_cell, new_res["upstream"])
    if cyc:
        return {
            "valid": False,
            "errors": [f"Circular dependency detected: {' -> '.join(cyc)}"],
            "previous_formula": fm.formula_expression,
        }

    if fm.excel_cell in new_res["errors"]:
        return {
            "valid": False,
            "errors": [new_res["errors"][fm.excel_cell]],
            "previous_formula": fm.formula_expression,
        }

    affected = []
    queue = list(new_res["downstream"].get(fm.excel_cell, []))
    seen = set()
    while queue:
        cur = queue.pop(0)
        if cur in seen or cur == fm.excel_cell:
            continue
        seen.add(cur)
        ov = prev_res["values"].get(cur)
        nv = new_res["values"].get(cur)
        if ov != nv:
            affected.append({"cell": cur, "previous": ov, "preview": nv})
        queue.extend(new_res["downstream"].get(cur, []))

    all_refs = list(c_refs) + [f"[{cid}] ({cid_to_coord.get(cid, 'CROSS_SHEET')})" for cid in cid_refs]
    return {
        "valid": True,
        "errors": [],
        "formula_id": fm.formula_id,
        "excel_cell": fm.excel_cell,
        "formula_version": fm.formula_version,
        "previous_formula": fm.formula_expression,
        "proposed_formula": proposed_expression.strip(),
        "previous_result": prev_res["values"].get(fm.excel_cell),
        "preview_result": new_res["values"].get(fm.excel_cell),
        "referenced_inputs": all_refs,
        "affected_downstream": affected,
    }


def save_tput_formula(
    *,
    formula_id: str,
    proposed_expression: str,
    change_reason: str,
    base_cells: dict[str, Any],
    user: User,
    external_cell_values: dict[str, Any] | None = None,
) -> dict[str, Any]:
    prev = preview_tput_formula(
        formula_id=formula_id,
        proposed_expression=proposed_expression,
        base_cells=base_cells,
        external_cell_values=external_cell_values,
    )
    if not prev.get("valid"):
        return {"saved": False, "errors": prev.get("errors", ["Verification failed."])}

    new_expr = prev["proposed_formula"]
    with transaction.atomic():
        fm = TPutFormula.objects.select_for_update().get(formula_id=formula_id)
        old_expr = fm.formula_expression
        old_ver = fm.formula_version
        if new_expr == old_expr:
            return {"saved": False, "errors": ["Proposed formula is identical to current formula."]}
        fm.formula_expression = new_expr
        fm.formula_version = old_ver + 1
        fm.updated_by = user
        fm.save(update_fields=["formula_expression", "formula_version", "updated_by", "updated_at"])

        TPutFormulaAudit.objects.create(
            formula=fm,
            previous_expression=old_expr,
            new_expression=new_expr,
            previous_version=old_ver,
            new_version=fm.formula_version,
            changed_by=user,
            change_reason=(change_reason or "Admin formula update")[:300],
        )
        GovernanceAuditLog.objects.create(
            event_type="FORMULA_EDIT",
            target_id=fm.formula_id,
            cell_id=fm.excel_cell,
            old_value=old_expr,
            new_value=new_expr,
            formula_version=fm.formula_version,
            actor=user,
        )
        ReportingTable.objects.filter(table_id="TPUT_MAIN").update(
            data_version=models_f_bump()
        )

    _get_cached_tput_formulas.cache_clear()
    return {
        "saved": True,
        "formula_id": fm.formula_id,
        "new_version": fm.formula_version,
        "new_expression": fm.formula_expression,
    }


def models_f_bump():
    from django.db.models import F
    return F("data_version") + 1
```

### `reports/services/tput_service.py`

```python
"""T'puts data & MySQL formula evaluation service for T'puts!A2:O21."""

from datetime import date, datetime, time, timedelta
from functools import lru_cache
import json
from pathlib import Path
from typing import Any

import openpyxl

from database.mysql_read_service import fetch_all
from reports.models import TPutManualEdit

WORKBOOK_PATH = Path(__file__).resolve().parent.parent.parent / "Energy and Loss report Master 2026.xlsm"
_CACHE_PATH = Path(__file__).resolve().parent / "tput_workbook_cache.json"

EDITABLE_COL_LETTERS = {"K", "M"}  # Only Design Capacity (K) and Density (M)
PROTECTED_COL_LETTERS = {"A", "B", "C", "D", "E", "F", "G", "I", "J", "N"}
FORMULA_COL_LETTERS = {"H", "L", "O"}


@lru_cache(maxsize=1)
def _load_tput_workbook_spec() -> dict[str, Any]:
    """Load T'puts!A2:O21 from fast JSON cache (auto-refreshed if .xlsm changes)."""
    if _CACHE_PATH.exists() and WORKBOOK_PATH.exists():
        if _CACHE_PATH.stat().st_mtime >= WORKBOOK_PATH.stat().st_mtime:
            with _CACHE_PATH.open("r", encoding="utf-8") as f:
                return json.load(f)

    wb_v = openpyxl.load_workbook(WORKBOOK_PATH, data_only=True, read_only=True)
    wb_f = openpyxl.load_workbook(WORKBOOK_PATH, data_only=False, read_only=True)
    ws_v = wb_v["T'puts"]
    ws_f = wb_f["T'puts"]

    headers = [str(ws_v.cell(2, c).value or "").strip().replace("\n", " ") for c in range(1, 16)]
    headers = [" ".join(h.split()) for h in headers]

    rows = []
    for r_idx in range(3, 22):  # 19 process rows: R03..R21
        vals = [ws_v.cell(r_idx, c).value for c in range(1, 16)]
        forms = [ws_f.cell(r_idx, c).value for c in range(1, 16)]
        rows.append({"row_index": r_idx, "values": vals, "formulas": forms})

    wb_v.close()
    wb_f.close()
    spec = {"headers": headers, "rows": rows}
    with _CACHE_PATH.open("w", encoding="utf-8") as f:
        json.dump(spec, f)
    return spec


def _parse_tag_expression(expr: Any) -> tuple[list[str], float]:
    """Parse 'TAG1+TAG2' or 'TAG1*1.20' into (tag_list, multiplier)."""
    if not expr or not isinstance(expr, str):
        return [], 1.0
    s = expr.strip()
    mult = 1.0
    if "*" in s:
        s, m_part = s.split("*", 1)
        try:
            mult = float(m_part.strip())
        except ValueError:
            mult = 1.0
    tags = [t.strip() for t in s.split("+") if t.strip()]
    return tags, mult


def fetch_phd_window_averages(report_date: date, tag_names: list[str]) -> dict[str, dict[str, Any]]:
    """Query MySQL tag_master + tag_readings over [report_date - 1 07:00, report_date 07:00)."""
    clean_tags = sorted({t for t in tag_names if t})
    if not clean_tags:
        return {}

    ph = ", ".join(["%s"] * len(clean_tags))
    tm_rows = fetch_all(
        f"SELECT tag_id, tag_name FROM tag_master WHERE tag_name IN ({ph})",
        clean_tags,
    )
    by_lower_tm = {r["tag_name"].lower(): r for r in tm_rows}
    tag_ids = [int(r["tag_id"]) for r in tm_rows]

    stats_by_id: dict[int, dict[str, Any]] = {}
    if tag_ids:
        win_start = datetime.combine(report_date - timedelta(days=1), time(7, 0, 0))
        win_end = datetime.combine(report_date, time(7, 0, 0))
        id_ph = ", ".join(["%s"] * len(tag_ids))
        tr_rows = fetch_all(
            f"""
            SELECT tag_id, COUNT(reading_id) AS samples, AVG(tag_value) AS avg_val
            FROM tag_readings
            WHERE tag_id IN ({id_ph})
              AND reading_timestamp >= %s
              AND reading_timestamp < %s
              AND tag_value IS NOT NULL
            GROUP BY tag_id
            """,
            [*tag_ids, win_start, win_end],
        )
        for r in tr_rows:
            stats_by_id[int(r["tag_id"])] = r

    out: dict[str, dict[str, Any]] = {}
    for t in clean_tags:
        tm = by_lower_tm.get(t.lower())
        if not tm:
            out[t] = {"tag_id": None, "samples": 0, "avg": None, "status": "TAG_NOT_IN_MASTER"}
            continue
        tid = int(tm["tag_id"])
        st = stats_by_id.get(tid)
        if not st or st["avg_val"] is None:
            out[t] = {"tag_id": tid, "samples": 0, "avg": None, "status": "NO_READINGS_IN_WINDOW"}
            continue
        out[t] = {
            "tag_id": tid,
            "samples": int(st["samples"]),
            "avg": float(st["avg_val"]),
            "status": "OK",
        }
    return out


def _fmt_val(val: Any) -> str:
    if val is None or val == "":
        return ""
    if isinstance(val, float):
        return f"{val:,.4f}".rstrip("0").rstrip(".") if abs(val) < 1000 else f"{val:,.2f}"
    return str(val)


def build_tput_base_cells(report_date: date) -> tuple[dict[str, Any], dict[int, float | None], dict[int, str], dict[tuple[int, str], Any]]:
    """Assemble base cell values ('G3', 'K3', 'M3', ...) from MySQL PHD + TPutManualEdit + workbook."""
    spec = _load_tput_workbook_spec()
    col_letters = [chr(ord("A") + i) for i in range(15)]

    all_tags: list[str] = []
    for r in spec["rows"]:
        tags, _ = _parse_tag_expression(r["values"][4])
        all_tags.extend(tags)
    phd_stats = fetch_phd_window_averages(report_date, all_tags)

    edits_qs = TPutManualEdit.objects.filter(report_date=report_date)
    edits_map = {(e.row_index, e.column_letter): e for e in edits_qs}

    base_cells: dict[str, Any] = {}
    phd_by_row: dict[int, float | None] = {}
    phd_issue_by_row: dict[int, str] = {}

    for r in spec["rows"]:
        r_idx = r["row_index"]
        tags, mult = _parse_tag_expression(r["values"][4])
        phd_val = None
        if not tags:
            phd_issue_by_row[r_idx] = "No PHD tag defined in workbook"
        else:
            comp_vals = []
            missing_t = []
            for t in tags:
                st = phd_stats.get(t, {})
                if st.get("avg") is None:
                    missing_t.append(f"{t} ({st.get('status', 'MISSING')})")
                else:
                    comp_vals.append(st["avg"])
            if missing_t:
                phd_issue_by_row[r_idx] = "Missing PHD: " + ", ".join(missing_t)
            else:
                phd_val = sum(comp_vals) * mult
        phd_by_row[r_idx] = phd_val

        for c_i, col_l in enumerate(col_letters):
            coord = f"{col_l}{r_idx}"
            if col_l == "G":
                base_cells[coord] = phd_val
            elif (col_l in EDITABLE_COL_LETTERS or coord == "L21") and (r_idx, col_l) in edits_map:
                e = edits_map[(r_idx, col_l)]
                base_cells[coord] = e.numeric_value if e.numeric_value is not None else e.value_text
            else:
                base_cells[coord] = r["values"][c_i]

    return base_cells, phd_by_row, phd_issue_by_row, edits_map


def get_tput_table_data(report_date: date) -> dict[str, Any]:
    """Build complete T'puts!A2:O21 table combining Excel, MySQL PHD, TPutManualEdit, TPutFormula & CellRegistry."""
    from reports.services.cell_registry_service import get_tput_registry_maps
    from reports.services.tput_formula_engine import evaluate_tput_graph

    spec = _load_tput_workbook_spec()
    headers = spec["headers"]
    col_letters = [chr(ord("A") + i) for i in range(15)]

    reg_by_coord, _, _ = get_tput_registry_maps()
    base_cells, phd_by_row, phd_issue_by_row, edits_map = build_tput_base_cells(report_date)
    eval_res = evaluate_tput_graph(base_cells)

    rows_out = []
    anomalies = []
    cell_meta_map: dict[str, dict[str, Any]] = {}

    for r in spec["rows"]:
        r_idx = r["row_index"]
        proc_name = str(r["values"][0] or "").strip()
        if r_idx in phd_issue_by_row:
            anomalies.append(f"Row {r_idx} ({proc_name}): {phd_issue_by_row[r_idx]}")

        cells = []
        for c_i, col_l in enumerate(col_letters):
            coord = f"{col_l}{r_idx}"
            raw_v = r["values"][c_i]
            raw_f = r["formulas"][c_i]
            reg = reg_by_coord.get(coord)
            fm = eval_res["formulas"].get(coord)
            is_formula = bool(reg.is_formula_allowed) if reg else (fm is not None)
            is_phd = (reg.cell_type == "PHD") if reg else (col_l == "G" and bool(r["values"][4]))
            editable = bool(reg.is_editable) if reg else (col_l in EDITABLE_COL_LETTERS and raw_v != "-")

            if col_l == "M" and isinstance(raw_v, str) and raw_v not in ("-", ""):
                try:
                    float(raw_v)
                except ValueError:
                    if (r_idx, col_l) not in edits_map:
                        anomalies.append(f"Row {r_idx} ({proc_name}) {coord}: Non-numeric Excel Density '{raw_v}'")

            edit_rec = edits_map.get((r_idx, col_l)) if editable else None
            modified = False
            calc_status = "OK"
            if is_phd:
                disp = _fmt_val(phd_by_row.get(r_idx))
            elif fm is not None:
                calc_v = eval_res["values"].get(coord)
                disp = _fmt_val(calc_v)
                if coord in eval_res["errors"]:
                    calc_status = f"Error: {eval_res['errors'][coord]}"
                    anomalies.append(f"Row {r_idx} ({proc_name}) {coord}: {calc_status}")
                elif calc_v is None:
                    miss = eval_res["missing_inputs"].get(coord, [])
                    calc_status = f"Unavailable (missing: {', '.join(miss)})" if miss else "Unavailable"
            elif is_formula:
                disp = ""
                calc_status = "No formula in MySQL"
            elif edit_rec is not None:
                disp = edit_rec.value_text
                modified = True
            else:
                disp = "" if raw_v is None else _fmt_val(raw_v)

            is_num = col_l in {"G", "H", "K", "L", "M", "O"}
            reg = reg_by_coord.get(coord)
            meta = {
                "cell_id": reg.cell_id if reg else f"TPUT_R{r_idx:02d}_{col_l}",
                "sheet_name": reg.sheet_name if reg else "T'puts",
                "table_name": reg.table_name if reg else "Unit-Wise Throughput & Capacity",
                "row_name": reg.row_name if reg else proc_name,
                "column_name": reg.column_name if reg else headers[c_i],
                "cell_type": reg.cell_type if reg else ("FORMULA" if is_formula else ("PHD" if is_phd else ("MANUAL" if editable else "PROTECTED"))),
                "data_source": reg.data_source if reg else "Workbook Master",
                "is_editable": reg.is_editable if reg else editable,
                "is_formula_allowed": reg.is_formula_allowed if reg else is_formula,
                "is_protected": reg.is_protected if reg else (not editable and not is_formula),
                "formula_id": fm.formula_id if fm else "",
                "excel_cell": coord,
                "field_label": headers[c_i],
                "process_name": proc_name,
                "current_value": disp if disp != "" else "(Blank / Unavailable)",
                "original_excel_formula": fm.original_excel_formula if fm else "",
                "formula_expression": fm.formula_expression if fm else "",
                "formula_version": fm.formula_version if fm else 0,
                "referenced_inputs": ", ".join(eval_res["upstream"].get(coord, [])) or "None",
                "calc_status": calc_status,
            }
            cell_meta_map[f"R{r_idx:02d}_{col_l}"] = meta
            cells.append({
                "row_index": r_idx,
                "col_letter": col_l,
                "col_name": headers[c_i],
                "cell_key": f"R{r_idx:02d}_{col_l}",
                "display": disp,
                "is_numeric": is_num,
                "is_phd": is_phd,
                "is_formula": is_formula,
                "editable": editable,
                "modified": modified,
            })
        rows_out.append({"row_index": r_idx, "process_name": proc_name, "cells": cells})

    return {
        "headers": headers,
        "rows": rows_out,
        "anomalies": anomalies,
        "cell_meta_map": cell_meta_map,
        "window_label": f"{(report_date - timedelta(days=1)).isoformat()} 07:00:00 to {report_date.isoformat()} 07:00:00",
    }
```

### `reports/services/dynamic_tput_service.py`

```python
"""Fully database-driven T'Put service: dynamic columns/rows, modes, multi-tag, units, optimistic locking & audit."""

from datetime import date, timedelta
import json
import re
from typing import Any

from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import F

from accounts.models import is_portal_admin

from database.mysql_connection import get_mysql_connection
from database.mysql_read_service import fetch_all
from reports.models import (
    CellTagMapping,
    DynamicCellValue,
    GovernanceAuditLog,
    MeasurementMaster,
    MeasurementUnit,
    PortalCellRegistry,
    ReportingTable,
    TableColumn,
    TableRow,
    TPutFormula,
    TPutManualEdit,
)
from reports.services.cell_registry_service import get_tput_registry_maps
from reports.services.dynamic_seed_service import ensure_dynamic_tput_seeded
from reports.services.tput_formula_engine import _get_cached_tput_formulas, evaluate_tput_graph
from reports.services.tput_service import fetch_phd_window_averages


def _fmt_val(val: Any) -> str:
    if val is None or val == "":
        return ""
    if isinstance(val, float):
        return f"{val:,.4f}".rstrip("0").rstrip(".") if abs(val) < 1000 else f"{val:,.2f}"
    return str(val)


PROTECTED_MASTER_FIELDS = {
    "PROCESS",
    "PROCESS_TYPE",
    "UNIT_CAP_BASIS",
    "FEED_STREAMS",
    "TAG",
    "TAG_UOM",
    "UOM",
    "UOM_BASIS",
}


def _eligible_modes_for_cell(field_id: str, has_tags: bool) -> list[str]:
    if field_id in PROTECTED_MASTER_FIELDS:
        return ["PROTECTED"]
    modes = ["MANUAL", "FORMULA", "PROTECTED"]
    if has_tags:
        modes.insert(2, "SOURCE")
    return modes


def _safe_code(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_").upper()[:40] or "COL"


def _bump_table_version(table_id: str = "TPUT_MAIN") -> int:
    ReportingTable.objects.filter(table_id=table_id).update(data_version=F("data_version") + 1)
    return int(ReportingTable.objects.get(table_id=table_id).data_version)


def get_dynamic_tput_table(report_date: date, include_hidden_cols: bool = False) -> dict[str, Any]:
    """Build complete T'Put table dynamically from MySQL metadata & values."""
    tbl = ensure_dynamic_tput_seeded(report_date)

    cols_qs = TableColumn.objects.filter(table=tbl, is_active=True).select_related("measurement", "unit")
    if not include_hidden_cols:
        cols_qs = cols_qs.filter(is_visible=True)
    cols = list(cols_qs.order_by("display_order", "column_id"))

    rows = list(TableRow.objects.filter(table=tbl, is_active=True).order_by("display_order", "row_pk"))

    # Batch-fetch PortalCellRegistry, DynamicCellValue, CellTagMapping, TPutManualEdit
    regs = list(PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN"))
    reg_by_rc = {(r.row_id, r.field_id): r for r in regs}

    dvals = {
        dv.cell_id: dv
        for dv in DynamicCellValue.objects.filter(report_date=report_date, cell__table_id="TPUT_MAIN")
    }
    legacy_edits = {
        (e.row_index, e.column_letter): e
        for e in TPutManualEdit.objects.filter(report_date=report_date)
    }

    # Batch-fetch active CellTagMappings & live MySQL PHD readings
    mappings = list(
        CellTagMapping.objects.filter(is_active=True, cell__table_id="TPUT_MAIN").order_by("sequence_order", "mapping_id")
    )
    tags_by_cell: dict[str, list[CellTagMapping]] = {}
    all_tag_names: list[str] = []
    for m in mappings:
        tags_by_cell.setdefault(m.cell_id, []).append(m)
        all_tag_names.append(m.tag_name)
    phd_stats = fetch_phd_window_averages(report_date, all_tag_names)

    # Build base_cells keyed by both excel_coordinate (e.g. 'G3') AND cell_id (e.g. 'TPUT_R03_VALUE')
    base_cells: dict[str, Any] = {}
    source_val_by_cid: dict[str, float | None] = {}
    anomalies: list[str] = []

    for r in rows:
        for col in cols:
            reg = reg_by_rc.get((r.row_code, col.field_id))
            if not reg:
                continue
            dv = dvals.get(reg.cell_id)
            mode = dv.cell_mode if dv else col.default_mode

            # Resolve SOURCE value from CellTagMapping + tag_readings
            c_maps = tags_by_cell.get(reg.cell_id, [])
            src_val = None
            if c_maps:
                comp_vals = []
                missing = []
                for cm in c_maps:
                    st = phd_stats.get(cm.tag_name, {})
                    if st.get("avg") is None:
                        missing.append(f"{cm.tag_name} ({st.get('status', 'MISSING')})")
                    else:
                        comp_vals.append(st["avg"])
                if not missing and comp_vals:
                    agg = c_maps[0].aggregation_method
                    if agg == "SUM":
                        src_val = sum(comp_vals)
                    elif agg == "MIN":
                        src_val = min(comp_vals)
                    elif agg == "MAX":
                        src_val = max(comp_vals)
                    elif agg == "NONE":
                        src_val = comp_vals[0]
                    else:  # AVG
                        src_val = sum(comp_vals) / len(comp_vals) if len(c_maps) > 1 and agg == "AVG" else sum(comp_vals)
                    # Special workbook *1.20 multiplier preserved for R18 ASP
                    if reg.cell_id == "TPUT_R18_VALUE":
                        src_val *= 1.20
                elif mode == "SOURCE":
                    anomalies.append(f"{r.row_code} ({r.row_name}) {col.column_name}: Missing PHD {', '.join(missing)}")
            source_val_by_cid[reg.cell_id] = src_val

            # Choose effective base value for downstream formula evaluation
            eff_val: Any = None
            if mode == "SOURCE":
                eff_val = dv.override_value if (dv and dv.is_overridden) else src_val
            elif mode == "MANUAL":
                # Check legacy TPutManualEdit first if newer or DynamicCellValue
                r_num = int(r.row_code[1:]) if r.row_code.startswith("R") and r.row_code[1:].isdigit() else 0
                leg = legacy_edits.get((r_num, col.col_code))
                if dv and dv.numeric_value is not None:
                    eff_val = dv.numeric_value
                elif dv and dv.text_value != "":
                    eff_val = dv.text_value
                elif leg is not None:
                    eff_val = leg.numeric_value if leg.numeric_value is not None else leg.value_text
            elif mode == "PROTECTED" and dv:
                eff_val = dv.numeric_value if dv.numeric_value is not None else dv.text_value

            base_cells[reg.cell_id] = eff_val
            if reg.excel_coordinate:
                base_cells[reg.excel_coordinate] = eff_val

    eval_res = evaluate_tput_graph(base_cells)

    # Assemble UI table rows
    rows_out = []
    cell_meta_map: dict[str, dict[str, Any]] = {}

    for r in rows:
        row_cells = []
        for col in cols:
            reg = reg_by_rc.get((r.row_code, col.field_id))
            if not reg:
                continue
            dv = dvals.get(reg.cell_id)
            mode = dv.cell_mode if dv else col.default_mode
            fm = eval_res["formulas"].get(reg.excel_coordinate) or eval_res["formulas"].get(reg.cell_id)
            f_key = fm.excel_cell if fm else reg.excel_coordinate

            is_formula = mode == "FORMULA"
            is_source = mode == "SOURCE"
            is_manual = mode == "MANUAL"

            calc_status = "OK"
            if is_source:
                raw_v = dv.override_value if (dv and dv.is_overridden) else source_val_by_cid.get(reg.cell_id)
                disp = _fmt_val(raw_v)
            elif is_formula:
                calc_v = eval_res["values"].get(f_key)
                disp = _fmt_val(calc_v)
                if f_key in eval_res["errors"]:
                    calc_status = f"Error: {eval_res['errors'][f_key]}"
                elif calc_v is None:
                    miss = eval_res["missing_inputs"].get(f_key, [])
                    calc_status = f"Unavailable (missing: {', '.join(miss)})" if miss else "Unavailable"
            elif is_manual:
                raw_v = base_cells.get(reg.cell_id)
                disp = _fmt_val(raw_v)
            else:
                disp = dv.text_value if dv else ""

            c_tags = [
                {
                    "mapping_id": cm.mapping_id,
                    "tag_id": cm.tag_id,
                    "tag_name": cm.tag_name,
                    "role": cm.mapping_role,
                    "order": cm.sequence_order,
                    "aggregation": cm.aggregation_method,
                }
                for cm in tags_by_cell.get(reg.cell_id, [])
            ]

            meta = {
                "cell_id": reg.cell_id,
                "sheet_name": reg.sheet_name,
                "table_name": tbl.table_name,
                "row_pk": r.row_pk,
                "row_code": r.row_code,
                "row_name": r.row_name,
                "column_id": col.column_id,
                "col_code": col.col_code,
                "column_name": col.column_name,
                "cell_mode": mode,
                "cell_type": mode,
                "data_type": col.data_type,
                "unit_symbol": col.unit.unit_symbol if col.unit else "-",
                "measurement_name": col.measurement.measurement_name if col.measurement else "-",
                "data_source": reg.data_source,
                "source_info": f"PHD Tag ({len(c_tags)} mapped)" if c_tags else (reg.data_source or "N/A"),
                "is_master_protected": reg.field_id in PROTECTED_MASTER_FIELDS,
                "eligible_modes": _eligible_modes_for_cell(reg.field_id, bool(c_tags)),
                "is_editable": is_manual,
                "is_formula_allowed": is_formula,
                "is_protected": mode == "PROTECTED",
                "version": dv.version if dv else 1,
                "current_value": disp if disp != "" else "(Blank / Unavailable)",
                "formula_id": fm.formula_id if fm else "",
                "excel_cell": reg.excel_coordinate,
                "original_excel_formula": fm.original_excel_formula if fm else "",
                "formula_expression": fm.formula_expression if fm else "",
                "formula_version": fm.formula_version if fm else 0,
                "referenced_inputs": ", ".join(eval_res["upstream"].get(f_key, [])) or "None",
                "calc_status": calc_status,
                "tags": c_tags,
            }
            cell_meta_map[reg.cell_id] = meta
            row_cells.append({
                "cell_id": reg.cell_id,
                "col_code": col.col_code,
                "column_id": col.column_id,
                "column_name": col.column_name,
                "display": disp,
                "is_numeric": col.data_type in ("NUMBER", "INTEGER"),
                "cell_mode": mode,
                "editable": is_manual,
                "is_formula": is_formula,
                "is_source": is_source,
                "version": dv.version if dv else 1,
            })
        rows_out.append({
            "row_pk": r.row_pk,
            "row_code": r.row_code,
            "row_name": r.row_name,
            "cells": row_cells,
        })

    return {
        "table": tbl,
        "data_version": tbl.data_version,
        "columns": cols,
        "rows": rows_out,
        "anomalies": anomalies,
        "cell_meta_map": cell_meta_map,
        "window_label": f"{(report_date - timedelta(days=1)).isoformat()} 07:00:00 to {report_date.isoformat()} 07:00:00",
    }


def save_dynamic_manual_cells(
    *,
    report_date: date,
    updates: list[dict[str, Any]],  # [{"cell_id": ..., "value": ..., "version": ...}]
    user: User,
) -> dict[str, Any]:
    """Save Admin manual cell edits with optimistic locking & GovernanceAuditLog."""
    saved = 0
    with transaction.atomic():
        for item in updates:
            cid = item["cell_id"]
            new_text = str(item.get("value") or "").strip()
            expected_ver = item.get("version")

            reg = PortalCellRegistry.objects.filter(cell_id=cid).first()
            if not reg:
                continue
            dv, _ = DynamicCellValue.objects.select_for_update().get_or_create(
                cell=reg,
                report_date=report_date,
                defaults={"cell_mode": "SOURCE" if reg.cell_type == "PHD" else reg.cell_type},
            )
            if dv.cell_mode != "MANUAL":
                continue  # Server-side protection for SOURCE, FORMULA, PROTECTED
            if expected_ver is not None and int(expected_ver) != dv.version:
                return {
                    "saved": False,
                    "conflict": True,
                    "error": f"Simultaneous edit conflict on {cid} (expected v{expected_ver}, current v{dv.version}). Refresh and retry.",
                }

            old_disp = dv.text_value
            if new_text == old_disp:
                continue
            try:
                num_v = float(new_text.replace(",", "")) if new_text != "" else None
            except ValueError:
                num_v = None

            dv.text_value = new_text[:255]
            dv.numeric_value = num_v
            dv.version += 1
            dv.updated_by = user
            dv.save()

            GovernanceAuditLog.objects.create(
                event_type="CELL_EDIT",
                target_id=cid,
                cell_id=cid,
                old_value=old_disp,
                new_value=new_text,
                actor=user,
            )
            saved += 1

        if saved:
            _bump_table_version("TPUT_MAIN")

    return {"saved": True, "count": saved, "data_version": ReportingTable.objects.get(table_id="TPUT_MAIN").data_version}


def switch_cell_mode(
    *,
    report_date: date,
    cell_id: str,
    new_mode: str,
    user: User,
    confirmed: bool = False,
    change_reason: str = "",
) -> dict[str, Any]:
    """Switch a cell between MANUAL, FORMULA, SOURCE, PROTECTED while preserving values, formulas & tag mappings."""
    if not is_portal_admin(user):
        return {"ok": False, "error": "Admin authorization required to switch cell mode."}
    if new_mode not in ("MANUAL", "FORMULA", "SOURCE", "PROTECTED"):
        return {"ok": False, "error": f"Invalid mode: {new_mode}"}

    with transaction.atomic():
        reg = PortalCellRegistry.objects.select_for_update().get(cell_id=cell_id)
        dv, _ = DynamicCellValue.objects.select_for_update().get_or_create(
            cell=reg,
            report_date=report_date,
            defaults={"cell_mode": "SOURCE" if reg.cell_type == "PHD" else reg.cell_type},
        )
        old_mode = dv.cell_mode
        if old_mode == new_mode:
            return {"ok": True, "mode": new_mode, "old_mode": old_mode, "open_formula_editor": False}

        # Master-data / identifier cells cannot be switched out of PROTECTED
        if reg.field_id in PROTECTED_MASTER_FIELDS and new_mode != "PROTECTED":
            return {
                "ok": False,
                "error": f"Cell {cell_id} ({reg.column_name}) is protected master data and cannot be switched to {new_mode}.",
            }

        # SOURCE mode requires at least one active tag mapping
        if new_mode == "SOURCE":
            has_tag = CellTagMapping.objects.filter(cell=reg, is_active=True).exists()
            if not has_tag:
                return {
                    "ok": False,
                    "error": "Cannot switch to SOURCE: no active PHD tag mapping configured. Add a tag mapping first.",
                }

        # Transitions to or from PROTECTED require explicit Admin confirmation
        if (new_mode == "PROTECTED" or old_mode == "PROTECTED") and not confirmed:
            return {
                "ok": False,
                "error": "Confirmation required to switch to or from PROTECTED mode.",
            }

        coord = reg.excel_coordinate or reg.cell_id
        prev_formula = (
            TPutFormula.objects.filter(excel_cell=coord).first()
            or TPutFormula.objects.filter(formula_id=f"FRM_{reg.cell_id}"[:40]).first()
        )
        prev_val = dv.numeric_value if dv.numeric_value is not None else dv.text_value

        dv.cell_mode = new_mode
        dv.version += 1
        dv.updated_by = user
        dv.save()

        reg.cell_type = "PHD" if new_mode == "SOURCE" else new_mode
        reg.is_editable = new_mode == "MANUAL"
        reg.is_formula_allowed = new_mode == "FORMULA"
        reg.is_protected = new_mode in ("SOURCE", "PROTECTED")
        reg.save()

        # Preserve existing TPutFormula if present; only create draft if missing when switching to FORMULA
        if new_mode == "FORMULA":
            if prev_formula:
                if not prev_formula.is_active:
                    prev_formula.is_active = True
                    prev_formula.save(update_fields=["is_active", "updated_at"])
            else:
                TPutFormula.objects.create(
                    formula_id=f"FRM_{reg.cell_id}"[:40],
                    row_index=0,
                    column_letter=reg.field_id[:4],
                    excel_cell=coord[:12] if len(coord) <= 12 else reg.cell_id[:12],
                    field_label=reg.column_name[:64],
                    original_excel_formula="",
                    formula_expression="=0",
                    formula_version=1,
                    is_active=True,
                    updated_by=user,
                )
            _get_cached_tput_formulas.cache_clear()

        new_val = dv.numeric_value if dv.numeric_value is not None else dv.text_value
        GovernanceAuditLog.objects.create(
            event_type="MODE_SWITCH",
            target_id=cell_id,
            cell_id=cell_id,
            old_value=json.dumps({
                "mode": old_mode,
                "value": prev_val,
                "formula_id": prev_formula.formula_id if prev_formula else None,
                "formula": prev_formula.formula_expression if prev_formula else None,
            }, default=str),
            new_value=json.dumps({
                "mode": new_mode,
                "value": new_val,
                "reason": change_reason or "",
            }, default=str),
            formula_version=prev_formula.formula_version if prev_formula else None,
            actor=user,
        )
        _bump_table_version("TPUT_MAIN")

    get_tput_registry_maps.cache_clear()
    return {
        "ok": True,
        "mode": new_mode,
        "old_mode": old_mode,
        "open_formula_editor": (new_mode == "FORMULA"),
    }


def add_dynamic_row(*, report_date: date, row_name: str, user: User) -> TableRow:
    """Add a new row to TPUT_MAIN and generate permanent Cell IDs for all active columns."""
    tbl = ensure_dynamic_tput_seeded(report_date)
    with transaction.atomic():
        last_order = TableRow.objects.filter(table=tbl).order_by("-display_order").values_list("display_order", flat=True).first() or 0
        next_num = TableRow.objects.filter(table=tbl).count() + 3
        row_code = f"R{next_num:02d}"
        while TableRow.objects.filter(table=tbl, row_code=row_code).exists():
            next_num += 1
            row_code = f"R{next_num:02d}"

        row_obj = TableRow.objects.create(
            table=tbl,
            row_code=row_code,
            row_name=row_name.strip(),
            display_order=last_order + 1,
            is_active=True,
        )

        cols = list(TableColumn.objects.filter(table=tbl, is_active=True).order_by("display_order"))
        for col in cols:
            cid = f"TPUT_{row_code}_{col.field_id}"
            coord = f"{col.col_code}{next_num}" if len(col.col_code) <= 2 else cid[:16]
            is_first = col.col_code == "A"
            mode = "PROTECTED" if is_first else col.default_mode
            reg = PortalCellRegistry.objects.create(
                cell_id=cid,
                sheet_id="TPUT",
                sheet_name="T'puts",
                table_id="TPUT_MAIN",
                table_name=tbl.table_name,
                row_id=row_code,
                row_name=row_obj.row_name,
                field_id=col.field_id,
                column_name=col.column_name,
                excel_coordinate=coord,
                cell_type="PHD" if mode == "SOURCE" else mode,
                data_source="Dynamic Row",
                is_editable=(mode == "MANUAL"),
                is_formula_allowed=(mode == "FORMULA"),
                is_protected=(mode in ("SOURCE", "PROTECTED")),
            )
            DynamicCellValue.objects.create(
                cell=reg,
                report_date=report_date,
                cell_mode=mode,
                text_value=row_obj.row_name if is_first else "",
                updated_by=user,
            )

        GovernanceAuditLog.objects.create(
            event_type="ROW_ADD",
            target_id=row_code,
            row_id=row_obj.row_pk,
            new_value=row_obj.row_name,
            actor=user,
        )
        _bump_table_version("TPUT_MAIN")

    get_tput_registry_maps.cache_clear()
    return row_obj


def add_dynamic_column(
    *,
    report_date: date,
    column_name: str,
    data_type: str,
    default_mode: str,
    measurement_id: int | None,
    unit_id: int | None,
    is_required: bool,
    user: User,
) -> dict[str, Any]:
    """Add a new column to TPUT_MAIN, validate unit compatibility, and generate Cell IDs for all rows."""
    tbl = ensure_dynamic_tput_seeded(report_date)
    meas = MeasurementMaster.objects.filter(measurement_id=measurement_id, is_active=True).first() if measurement_id else None
    unit = MeasurementUnit.objects.filter(unit_id=unit_id, is_active=True).first() if unit_id else None
    if unit and meas and unit.measurement_id != meas.measurement_id:
        return {"ok": False, "error": f"Incompatible unit '{unit.unit_symbol}' for measurement '{meas.measurement_name}'."}
    if unit_id and not unit:
        return {"ok": False, "error": "Selected unit is inactive or does not exist."}

    with transaction.atomic():
        last_order = TableColumn.objects.filter(table=tbl).order_by("-display_order").values_list("display_order", flat=True).first() or 0
        base_fid = _safe_code(column_name)
        field_id = base_fid
        idx = 1
        while TableColumn.objects.filter(table=tbl, field_id=field_id).exists():
            idx += 1
            field_id = f"{base_fid[:34]}_{idx}"
        col_code = f"C{TableColumn.objects.filter(table=tbl).count() + 1:02d}"

        col_obj = TableColumn.objects.create(
            table=tbl,
            col_code=col_code,
            field_id=field_id,
            column_name=column_name.strip(),
            display_order=last_order + 1,
            data_type=data_type,
            default_mode=default_mode,
            measurement=meas,
            unit=unit,
            is_visible=True,
            is_required=is_required,
            is_active=True,
        )

        rows = list(TableRow.objects.filter(table=tbl, is_active=True))
        for r in rows:
            cid = f"TPUT_{r.row_code}_{field_id}"[:80]
            reg = PortalCellRegistry.objects.create(
                cell_id=cid,
                sheet_id="TPUT",
                sheet_name="T'puts",
                table_id="TPUT_MAIN",
                table_name=tbl.table_name,
                row_id=r.row_code,
                row_name=r.row_name,
                field_id=field_id,
                column_name=col_obj.column_name,
                excel_coordinate=cid[:16],
                cell_type="PHD" if default_mode == "SOURCE" else default_mode,
                data_source="Dynamic Column",
                is_editable=(default_mode == "MANUAL"),
                is_formula_allowed=(default_mode == "FORMULA"),
                is_protected=(default_mode in ("SOURCE", "PROTECTED")),
            )
            DynamicCellValue.objects.create(
                cell=reg,
                report_date=report_date,
                cell_mode=default_mode,
                updated_by=user,
            )

        GovernanceAuditLog.objects.create(
            event_type="COL_ADD",
            target_id=field_id,
            column_id=col_obj.column_id,
            new_value=col_obj.column_name,
            actor=user,
        )
        _bump_table_version("TPUT_MAIN")

    get_tput_registry_maps.cache_clear()
    return {"ok": True, "column": col_obj}


def _find_formula_dependents_for_cells(cell_ids: list[str], coords: list[str]) -> list[str]:
    targets = set(cell_ids) | {c for c in coords if c}
    hits = []
    for fm in TPutFormula.objects.filter(is_active=True):
        if fm.excel_cell in targets:
            hits.append(fm.formula_id)
            continue
        expr = fm.formula_expression.upper()
        for t in targets:
            if f"[{t.upper()}]" in expr or re.search(rf"(?<![A-Z0-9_]){re.escape(t.upper())}(?![A-Z0-9_])", expr):
                if fm.formula_id not in hits:
                    hits.append(fm.formula_id)
    return hits


def soft_delete_dynamic_row(*, row_pk: int, user: User) -> dict[str, Any]:
    row = TableRow.objects.filter(row_pk=row_pk, is_active=True).first()
    if not row:
        return {"ok": False, "error": "Row not found."}
    regs = list(PortalCellRegistry.objects.filter(table_id="TPUT_MAIN", row_id=row.row_code))
    deps = _find_formula_dependents_for_cells([r.cell_id for r in regs], [r.excel_coordinate for r in regs])
    if deps:
        return {"ok": False, "error": f"Cannot delete row '{row.row_name}': referenced by formula(s) {', '.join(deps[:5])}."}

    with transaction.atomic():
        row.is_active = False
        row.save(update_fields=["is_active", "updated_at"])
        GovernanceAuditLog.objects.create(
            event_type="ROW_DELETE",
            target_id=row.row_code,
            row_id=row.row_pk,
            old_value=row.row_name,
            new_value="SOFT_DELETED",
            actor=user,
        )
        _bump_table_version("TPUT_MAIN")
    return {"ok": True}


def soft_delete_dynamic_column(*, column_id: int, user: User) -> dict[str, Any]:
    col = TableColumn.objects.filter(column_id=column_id, is_active=True).first()
    if not col:
        return {"ok": False, "error": "Column not found."}
    regs = list(PortalCellRegistry.objects.filter(table_id="TPUT_MAIN", field_id=col.field_id))
    deps = _find_formula_dependents_for_cells([r.cell_id for r in regs], [r.excel_coordinate for r in regs])
    if deps:
        return {"ok": False, "error": f"Cannot delete column '{col.column_name}': referenced by formula(s) {', '.join(deps[:5])}."}

    with transaction.atomic():
        col.is_active = False
        col.save(update_fields=["is_active", "updated_at"])
        GovernanceAuditLog.objects.create(
            event_type="COL_DELETE",
            target_id=col.field_id,
            column_id=col.column_id,
            old_value=col.column_name,
            new_value="SOFT_DELETED",
            actor=user,
        )
        _bump_table_version("TPUT_MAIN")
    return {"ok": True}


def update_column_config(
    *,
    column_id: int,
    column_name: str,
    display_order: int,
    is_visible: bool,
    measurement_id: int | None,
    unit_id: int | None,
    user: User,
) -> dict[str, Any]:
    col = TableColumn.objects.filter(column_id=column_id, is_active=True).first()
    if not col:
        return {"ok": False, "error": "Column not found."}
    meas = MeasurementMaster.objects.filter(measurement_id=measurement_id, is_active=True).first() if measurement_id else None
    unit = MeasurementUnit.objects.filter(unit_id=unit_id, is_active=True).first() if unit_id else None
    if unit and meas and unit.measurement_id != meas.measurement_id:
        return {"ok": False, "error": f"Incompatible unit '{unit.unit_symbol}' for measurement '{meas.measurement_name}'."}
    if unit_id and not unit:
        return {"ok": False, "error": "Inactive or invalid unit selected."}

    with transaction.atomic():
        old_name = col.column_name
        col.column_name = column_name.strip() or old_name
        col.display_order = display_order
        col.is_visible = is_visible
        col.measurement = meas
        col.unit = unit
        col.save()
        if col.column_name != old_name:
            PortalCellRegistry.objects.filter(table_id="TPUT_MAIN", field_id=col.field_id).update(
                column_name=col.column_name
            )
            GovernanceAuditLog.objects.create(
                event_type="COL_RENAME",
                target_id=col.field_id,
                column_id=col.column_id,
                old_value=old_name,
                new_value=col.column_name,
                actor=user,
            )
        else:
            GovernanceAuditLog.objects.create(
                event_type="COL_CONFIG",
                target_id=col.field_id,
                column_id=col.column_id,
                new_value=f"order={display_order}, visible={is_visible}",
                actor=user,
            )
        _bump_table_version("TPUT_MAIN")
    get_tput_registry_maps.cache_clear()
    return {"ok": True}


def create_tag_in_master(*, tag_name: str, description: str, unit_id: int | None, tag_type: str, user: User) -> dict[str, Any]:
    """Insert a new tag into MySQL tag_master via the dedicated Tag Management page."""
    tname = tag_name.strip()
    if not tname:
        return {"ok": False, "error": "Tag name is required."}
    existing = fetch_all("SELECT tag_id FROM tag_master WHERE tag_name = %s", [tname])
    if existing:
        return {"ok": False, "error": f"Tag '{tname}' already exists in tag_master."}
    with get_mysql_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO tag_master (tag_name, description, unit_id, tag_type, source_sheet, verification_status, is_active) "
            "VALUES (%s, %s, %s, %s, %s, %s, 1)",
            (tname, description.strip(), unit_id, tag_type or "PHYSICAL", "T'puts", "ADMIN_CREATED"),
        )
        conn.commit()
        new_id = cur.lastrowid
        cur.close()
    GovernanceAuditLog.objects.create(event_type="TAG_CREATE", target_id=tname, new_value=f"tag_id={new_id}", actor=user)
    return {"ok": True, "tag_id": new_id, "tag_name": tname}
```

### `reports/services/dynamic_seed_service.py`

```python
"""Idempotent MySQL seeding for dynamic T'Put structure, Measurement/Units, and Tag Mappings."""

from datetime import date

from django.db import transaction

from database.mysql_read_service import fetch_all
from reports.models import (
    CellTagMapping,
    DynamicCellValue,
    MeasurementMaster,
    MeasurementUnit,
    PortalCellRegistry,
    ReportingTable,
    TableColumn,
    TableRow,
)
from reports.services.cell_registry_service import TPUT_COL_FIELD_MAP, ensure_tput_cell_registry_seeded
from reports.services.tput_service import _load_tput_workbook_spec, _parse_tag_expression


def ensure_measurements_and_units_seeded() -> None:
    if MeasurementMaster.objects.exists():
        return
    with transaction.atomic():
        cats = {
            "Mass": "Mass / weight measurements",
            "Volume": "Liquid volume measurements",
            "Mass Flow": "Mass flow rate",
            "Volumetric Flow": "Volumetric / gas flow rate",
            "Density": "Mass per unit volume",
            "General": "Text / unitless / percentage",
        }
        m_objs = {k: MeasurementMaster.objects.create(measurement_name=k, description=v) for k, v in cats.items()}

        u_specs = [
            ("Mass", "Metric Ton", "MT", 1.0),
            ("Mass", "Kilogram", "kg", 0.001),
            ("Volume", "Cubic Meter", "m3", 1.0),
            ("Volume", "Barrel", "bbl", 0.159),
            ("Mass Flow", "Metric Ton per Hour", "MT/hr", 1.0),
            ("Mass Flow", "Metric Ton per Day", "MT/day", 1.0 / 24.0),
            ("Mass Flow", "Kilogram per Hour", "kg/hr", 0.001),
            ("Volumetric Flow", "Cubic Meter per Hour", "m3/hr", 1.0),
            ("Volumetric Flow", "Cubic Meter per Day", "m3/day", 1.0 / 24.0),
            ("Volumetric Flow", "Barrels per Day", "bbl/day", 0.159 / 24.0),
            ("Volumetric Flow", "Thousand Nm3 per Hour", "KNM3/hr", 1.0),
            ("Volumetric Flow", "Thousand Nm3 per Day", "KNM3/day", 1.0 / 24.0),
            ("Density", "Kilogram per Cubic Meter", "kg/m3", 1.0),
            ("General", "Unitless", "-", 1.0),
        ]
        for m_name, u_name, sym, cf in u_specs:
            MeasurementUnit.objects.create(
                measurement=m_objs[m_name],
                unit_name=u_name,
                unit_symbol=sym,
                conversion_factor=cf,
                is_active=True,
            )


def ensure_dynamic_tput_seeded(report_date: date = date(2026, 12, 7)) -> ReportingTable:
    """Idempotently populate ReportingTable, TableColumn, TableRow, DynamicCellValue & CellTagMapping."""
    ensure_measurements_and_units_seeded()
    ensure_tput_cell_registry_seeded()

    tbl, _ = ReportingTable.objects.get_or_create(
        table_id="TPUT_MAIN",
        defaults={"sheet_name": "T'puts", "table_name": "Unit-Wise Throughput & Capacity", "data_version": 1},
    )

    if TableColumn.objects.filter(table=tbl).exists():
        return tbl

    spec = _load_tput_workbook_spec()
    headers = spec["headers"]
    col_letters = [chr(ord("A") + i) for i in range(15)]

    m_by_name = {m.measurement_name: m for m in MeasurementMaster.objects.all()}
    u_by_sym = {u.unit_symbol: u for u in MeasurementUnit.objects.all()}

    col_meta = {
        "A": ("TEXT", "PROTECTED", "General", "-"),
        "B": ("TEXT", "PROTECTED", "General", "-"),
        "C": ("TEXT", "PROTECTED", "General", "-"),
        "D": ("TEXT", "PROTECTED", "General", "-"),
        "E": ("TEXT", "PROTECTED", "General", "-"),
        "F": ("TEXT", "PROTECTED", "General", "-"),
        "G": ("NUMBER", "SOURCE", "Volumetric Flow", "m3/hr"),
        "H": ("NUMBER", "FORMULA", "Volumetric Flow", "m3/day"),
        "I": ("TEXT", "PROTECTED", "General", "-"),
        "J": ("TEXT", "PROTECTED", "General", "-"),
        "K": ("NUMBER", "MANUAL", "Volumetric Flow", "bbl/day"),
        "L": ("NUMBER", "FORMULA", "Volumetric Flow", "bbl/day"),
        "M": ("NUMBER", "MANUAL", "Density", "kg/m3"),
        "N": ("TEXT", "PROTECTED", "General", "-"),
        "O": ("NUMBER", "FORMULA", "Mass Flow", "MT/day"),
    }

    with transaction.atomic():
        for idx, col_l in enumerate(col_letters):
            dtype, dmode, m_name, u_sym = col_meta[col_l]
            TableColumn.objects.create(
                table=tbl,
                col_code=col_l,
                field_id=TPUT_COL_FIELD_MAP[col_l],
                column_name=headers[idx],
                display_order=idx + 1,
                data_type=dtype,
                default_mode=dmode,
                measurement=m_by_name.get(m_name),
                unit=u_by_sym.get(u_sym),
                is_visible=True,
                is_active=True,
            )

        reg_by_coord = {
            r.excel_coordinate: r
            for r in PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN")
        }

        # Fetch tag_master once for initial CellTagMapping
        tm_rows = fetch_all("SELECT tag_id, tag_name FROM tag_master")
        tm_by_lower = {r["tag_name"].lower(): r for r in tm_rows}

        for r_order, r in enumerate(spec["rows"], 1):
            r_idx = r["row_index"]
            row_code = f"R{r_idx:02d}"
            proc_name = str(r["values"][0] or "").strip()
            TableRow.objects.create(
                table=tbl,
                row_code=row_code,
                row_name=proc_name,
                display_order=r_order,
                is_active=True,
            )

            for c_i, col_l in enumerate(col_letters):
                coord = f"{col_l}{r_idx}"
                reg = reg_by_coord.get(coord)
                if not reg:
                    continue
                raw_v = r["values"][c_i]
                num_v = None
                txt_v = ""
                if isinstance(raw_v, (int, float)) and not isinstance(raw_v, bool):
                    num_v = float(raw_v)
                    txt_v = str(raw_v)
                elif raw_v is not None:
                    txt_v = str(raw_v)

                mode = "SOURCE" if reg.cell_type == "PHD" else reg.cell_type
                DynamicCellValue.objects.get_or_create(
                    cell=reg,
                    report_date=report_date,
                    defaults={
                        "cell_mode": mode,
                        "text_value": txt_v[:255],
                        "numeric_value": num_v if mode == "MANUAL" else None,
                    },
                )

                # Seed multi-tag mappings on column G (PHD source cells)
                if col_l == "G" and r["values"][4]:
                    tags, _ = _parse_tag_expression(r["values"][4])
                    for seq, t_name in enumerate(tags, 1):
                        tm = tm_by_lower.get(t_name.lower())
                        if tm:
                            CellTagMapping.objects.create(
                                cell=reg,
                                tag_id=int(tm["tag_id"]),
                                tag_name=tm["tag_name"],
                                mapping_role="PRIMARY" if seq == 1 else "COMPONENT",
                                sequence_order=seq,
                                aggregation_method="SUM" if len(tags) > 1 else "AVG",
                                is_active=True,
                            )
    return tbl
```

### `reports/services/cell_registry_service.py`

```python
"""Global Cell ID Registry service backed by MySQL reports_cell_registry."""

from functools import lru_cache
from typing import Any

from django.db.models import Q

from reports.models import PortalCellRegistry
from reports.services.tput_service import _load_tput_workbook_spec

TPUT_COL_FIELD_MAP: dict[str, str] = {
    "A": "PROCESS",
    "B": "PROCESS_TYPE",
    "C": "UNIT_CAP_BASIS",
    "D": "FEED_STREAMS",
    "E": "TAG",
    "F": "TAG_UOM",
    "G": "VALUE",
    "H": "TPUT_DAY",
    "I": "UOM",
    "J": "UOM_BASIS",
    "K": "DESIGN_CAP",
    "L": "UTIL_CAP",
    "M": "DENSITY",
    "N": "REMARKS",
    "O": "OUTPUT",
}


def _classify_tput_cell(col_l: str, r_idx: int, raw_v: Any, raw_f: Any, tag_expr: Any) -> tuple[str, str, bool, bool, bool]:
    """Classify an individual T'puts cell strictly from its workbook content (not column assumptions)."""
    is_excel_formula = isinstance(raw_f, str) and raw_f.startswith("=") and "_xll.ExcelCompanion" not in raw_f
    if is_excel_formula:
        return "FORMULA", "MySQL TPutFormula", False, True, False
    if col_l == "G" and tag_expr:
        return "PHD", "MySQL tag_readings (24h AVG)", False, False, True
    if (col_l in ("K", "M") and raw_v != "-") or (col_l == "L" and r_idx == 21):
        return "MANUAL", "MySQL TPutManualEdit / Workbook", True, False, False
    dsrc = "Workbook / tag_master" if col_l == "E" else "Workbook Master"
    return "PROTECTED", dsrc, False, False, True


def sync_tput_cell_registry_types() -> int:
    """Ensure all 285 T'puts cells exist and have accurate per-cell types without regenerating IDs."""
    spec = _load_tput_workbook_spec()
    headers = spec["headers"]
    col_letters = [chr(ord("A") + i) for i in range(15)]

    existing = {r.cell_id: r for r in PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN")}
    to_create: list[PortalCellRegistry] = []
    to_update: list[PortalCellRegistry] = []

    for r in spec["rows"]:
        r_idx = r["row_index"]
        row_id = f"R{r_idx:02d}"
        proc_name = str(r["values"][0] or "").strip()
        tag_expr = r["values"][4]
        for c_i, col_l in enumerate(col_letters):
            field_id = TPUT_COL_FIELD_MAP[col_l]
            coord = f"{col_l}{r_idx}"
            cell_id = f"TPUT_{row_id}_{field_id}"
            ctype, dsrc, is_edit, is_form, is_prot = _classify_tput_cell(
                col_l, r_idx, r["values"][c_i], r["formulas"][c_i], tag_expr
            )
            if cell_id in existing:
                rec = existing[cell_id]
                if (
                    rec.cell_type != ctype
                    or rec.data_source != dsrc
                    or rec.is_editable != is_edit
                    or rec.is_formula_allowed != is_form
                    or rec.is_protected != is_prot
                ):
                    rec.cell_type = ctype
                    rec.data_source = dsrc
                    rec.is_editable = is_edit
                    rec.is_formula_allowed = is_form
                    rec.is_protected = is_prot
                    to_update.append(rec)
            else:
                to_create.append(
                    PortalCellRegistry(
                        cell_id=cell_id,
                        sheet_id="TPUT",
                        sheet_name="T'puts",
                        table_id="TPUT_MAIN",
                        table_name="Unit-Wise Throughput & Capacity",
                        row_id=row_id,
                        row_name=proc_name,
                        field_id=field_id,
                        column_name=headers[c_i],
                        excel_coordinate=coord,
                        cell_type=ctype,
                        data_source=dsrc,
                        is_editable=is_edit,
                        is_formula_allowed=is_form,
                        is_protected=is_prot,
                    )
                )

    if to_create:
        PortalCellRegistry.objects.bulk_create(to_create, ignore_conflicts=True)
    if to_update:
        PortalCellRegistry.objects.bulk_update(
            to_update, ["cell_type", "data_source", "is_editable", "is_formula_allowed", "is_protected"]
        )
    get_tput_registry_maps.cache_clear()
    return PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN").count()


def ensure_tput_cell_registry_seeded() -> int:
    existing_count = PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN").count()
    if existing_count >= 285:
        return existing_count
    return sync_tput_cell_registry_types()


@lru_cache(maxsize=1)
def get_tput_registry_maps() -> tuple[dict[str, PortalCellRegistry], dict[str, str], dict[str, str]]:
    """Return cached (by_coord, cell_id_to_coord, coord_to_cell_id) from a single query."""
    qs = list(PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN"))
    if len(qs) < 285:
        sync_tput_cell_registry_types()
        qs = list(PortalCellRegistry.objects.filter(sheet_id="TPUT", table_id="TPUT_MAIN"))
    by_coord: dict[str, PortalCellRegistry] = {}
    cid_to_coord: dict[str, str] = {}
    coord_to_cid: dict[str, str] = {}
    for rec in qs:
        by_coord[rec.excel_coordinate] = rec
        cid_to_coord[rec.cell_id] = rec.excel_coordinate
        coord_to_cid[rec.excel_coordinate] = rec.cell_id
    return by_coord, cid_to_coord, coord_to_cid


def search_cell_registry(query: str = "", limit: int = 20) -> list[dict[str, Any]]:
    """Searchable cell registry autocomplete for Formula Editor."""
    ensure_tput_cell_registry_seeded()
    qs = PortalCellRegistry.objects.all()
    q = (query or "").strip()
    if q:
        qs = qs.filter(
            Q(cell_id__icontains=q)
            | Q(row_name__icontains=q)
            | Q(column_name__icontains=q)
            | Q(excel_coordinate__icontains=q)
            | Q(sheet_name__icontains=q)
        )
    return [
        {
            "cell_id": r.cell_id,
            "sheet_name": r.sheet_name,
            "table_name": r.table_name,
            "row_name": r.row_name,
            "column_name": r.column_name,
            "excel_coordinate": r.excel_coordinate,
            "cell_type": r.cell_type,
        }
        for r in qs[:limit]
    ]
```

---

## 4. Accounts

### `accounts/models.py`

```python
"""User role profile extending Django's built-in auth.User."""

from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    ROLE_USER = "USER"
    ROLE_ADMIN = "ADMIN"
    ROLE_CHOICES = [
        (ROLE_USER, "User (Reporting)"),
        (ROLE_ADMIN, "Admin (Reviewer & Config)"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=16, choices=ROLE_CHOICES, default=ROLE_USER)

    def __str__(self) -> str:
        return f"{self.user.username} ({self.role})"


def is_portal_admin(user: User) -> bool:
    """Return True if the authenticated user has ADMIN role or is Django staff/superuser."""
    if not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    profile = getattr(user, "profile", None)
    return bool(profile and profile.role == UserProfile.ROLE_ADMIN)
```

### `accounts/views.py`

```python
"""Authentication and Admin user/role management views."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

from accounts.models import UserProfile, is_portal_admin


@login_required
@user_passes_test(is_portal_admin, login_url="/")
def user_management_view(request):
    """Allow ADMIN users to create users and update USER/ADMIN roles."""
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create_user":
            username = (request.POST.get("username") or "").strip()
            password = request.POST.get("password") or ""
            role = request.POST.get("role") or UserProfile.ROLE_USER
            if not username or not password:
                messages.error(request, "Username and password are required.")
            elif User.objects.filter(username=username).exists():
                messages.error(request, f"User '{username}' already exists.")
            else:
                new_user = User.objects.create_user(username=username, password=password)
                if role == UserProfile.ROLE_ADMIN:
                    new_user.is_staff = True
                    new_user.save(update_fields=["is_staff"])
                UserProfile.objects.create(user=new_user, role=role)
                messages.success(request, f"Created {role} account '{username}'.")
            return redirect("accounts:user_management")

        if action == "update_role":
            user_id = request.POST.get("user_id")
            new_role = request.POST.get("role")
            target = User.objects.filter(id=user_id).first()
            if target and new_role in (UserProfile.ROLE_USER, UserProfile.ROLE_ADMIN):
                profile, _ = UserProfile.objects.get_or_create(user=target)
                profile.role = new_role
                profile.save(update_fields=["role"])
                target.is_staff = new_role == UserProfile.ROLE_ADMIN
                target.save(update_fields=["is_staff"])
                messages.success(request, f"Updated role for '{target.username}' to {new_role}.")
            return redirect("accounts:user_management")

        if action == "toggle_active":
            user_id = request.POST.get("user_id")
            target = User.objects.filter(id=user_id).first()
            if target and target != request.user:
                target.is_active = not target.is_active
                target.save(update_fields=["is_active"])
                state = "activated" if target.is_active else "deactivated"
                messages.success(request, f"Account '{target.username}' {state}.")
            return redirect("accounts:user_management")

    users = User.objects.select_related("profile").order_by("username")
    return render(
        request,
        "accounts/user_management.html",
        {
            "users": users,
            "is_admin": True,
            "active_nav": "user_management",
        },
    )
```
