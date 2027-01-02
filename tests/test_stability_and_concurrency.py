"""Tests for MySQL pool stability, transient read retry, session expiry, and multi-user concurrency."""

import os
import threading

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_portal.settings")
django.setup()

from datetime import date
from django.contrib.auth.models import User
from django.test import Client
from mysql.connector import errors as mysql_errors

from database import mysql_read_service
from database.mysql_read_service import fetch_all
from reports.models import DynamicCellValue

REPORT_DATE = date(2026, 12, 7)


def test_mysql_pool_handles_concurrent_burst_without_exhaustion():
    errs = []

    def worker():
        try:
            rows = fetch_all("SELECT SLEEP(0.15), tag_id FROM tag_master LIMIT 1")
            assert len(rows) == 1
        except Exception as exc:
            errs.append(f"{type(exc).__name__}: {exc}")

    threads = [threading.Thread(target=worker) for _ in range(15)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert errs == [], f"Pool errors under 15 concurrent threads: {errs}"


def test_transient_read_retry_recovers_safely():
    orig_conn_fn = mysql_read_service.get_mysql_connection
    calls = {"n": 0}

    class FailingOnceCM:
        def __enter__(self):
            calls["n"] += 1
            if calls["n"] == 1:
                raise mysql_errors.OperationalError("Simulated transient disconnect")
            self._inner = orig_conn_fn()
            return self._inner.__enter__()

        def __exit__(self, exc_type, exc_val, exc_tb):
            if hasattr(self, "_inner"):
                return self._inner.__exit__(exc_type, exc_val, exc_tb)
            return False

    try:
        mysql_read_service.get_mysql_connection = lambda: FailingOnceCM()
        rows = fetch_all("SELECT tag_id FROM tag_master LIMIT 1")
        assert len(rows) == 1
        assert calls["n"] == 2
    finally:
        mysql_read_service.get_mysql_connection = orig_conn_fn


def test_sync_state_reports_session_expiry_as_401_json_and_concurrent_edits():
    # Unauthenticated / expired session gets JSON 401 (not HTML 302)
    c_anon = Client()
    r_exp = c_anon.get("/tput/sync-state/")
    assert r_exp.status_code == 401
    assert r_exp.json()["session_expired"] is True

    # Authenticated Admin gets ok=True, is_admin=True, data_version
    c_admin = Client()
    assert c_admin.login(username="admin", password="Admin@123")
    r_ok = c_admin.get("/tput/sync-state/")
    assert r_ok.status_code == 200
    assert r_ok.json()["ok"] is True and r_ok.json()["is_admin"] is True

    # Repeated Admin edits + conflict check
    dv = DynamicCellValue.objects.get(cell__cell_id="TPUT_R03_DENSITY", report_date=REPORT_DATE)
    orig_val = dv.numeric_value
    for test_v in ("857.5", str(orig_val)):
        dv.refresh_from_db()
        r_save = c_admin.post("/tput/save/", data={"cell__TPUT_R03_DENSITY": test_v, "ver__TPUT_R03_DENSITY": str(dv.version)})
        assert r_save.status_code in (200, 302)
    # Stale version returns 409 Conflict
    r_stale = c_admin.post("/tput/save/", data={"cell__TPUT_R03_DENSITY": "999", "ver__TPUT_R03_DENSITY": "0"})
    assert r_stale.status_code == 409
