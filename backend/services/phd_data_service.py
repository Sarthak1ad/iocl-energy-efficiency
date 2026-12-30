"""Service for querying historical PHD tag readings from MySQL."""

from datetime import datetime, date, timedelta
from typing import Iterable
import pandas as pd

from backend.database.connection import query_df


def get_available_phd_date_bounds() -> tuple[date | None, date | None]:
    """Return min and max operating dates covered by tag_readings."""
    df = query_df(
        "SELECT MIN(reading_timestamp) AS min_ts, MAX(reading_timestamp) AS max_ts FROM tag_readings;"
    )
    if df.empty or df.loc[0, "min_ts"] is None:
        return None, None
    min_ts = pd.to_datetime(df.loc[0, "min_ts"]).date() + timedelta(days=1)
    max_ts = pd.to_datetime(df.loc[0, "max_ts"]).date()
    return min_ts, max_ts


def get_tag_window_stats(report_date: date, tag_names: Iterable[str]) -> dict[str, dict]:
    """Fetch 24h [date-1 07:00, date 07:00) avg/min/max/count using indexed tag_id lookup.

    Missing or NULL tags remain None (never silently coerced to 0).
    """
    names = list(dict.fromkeys(tag_names))
    if not names:
        return {}

    placeholders = ", ".join(["%s"] * len(names))
    tm_df = query_df(
        f"SELECT tag_id, tag_name, tag_type FROM tag_master WHERE tag_name IN ({placeholders});",
        names,
    )
    if tm_df.empty:
        return {}

    tag_ids = [int(tid) for tid in tm_df["tag_id"].tolist()]
    end_dt = datetime.combine(report_date, datetime.min.time()) + timedelta(hours=7)
    start_dt = end_dt - timedelta(days=1)

    id_ph = ", ".join(["%s"] * len(tag_ids))
    tr_df = query_df(
        f"""
        SELECT
            tag_id,
            COUNT(reading_id) AS sample_count,
            AVG(tag_value) AS avg_val,
            MIN(tag_value) AS min_val,
            MAX(tag_value) AS max_val,
            AVG(confidence) AS avg_confidence
        FROM tag_readings
        WHERE tag_id IN ({id_ph})
          AND reading_timestamp >= %s
          AND reading_timestamp < %s
        GROUP BY tag_id;
        """,
        [*tag_ids, start_dt, end_dt],
    )

    stats_by_id = {}
    if not tr_df.empty:
        for _, row in tr_df.iterrows():
            stats_by_id[int(row["tag_id"])] = row

    by_lower = {}
    for _, tm_row in tm_df.iterrows():
        tid = int(tm_row["tag_id"])
        srow = stats_by_id.get(tid)
        rec = {
            "tag_id": tid,
            "db_tag_name": tm_row["tag_name"],
            "tag_type": tm_row["tag_type"],
            "sample_count": int(srow["sample_count"]) if srow is not None else 0,
            "avg": float(srow["avg_val"]) if (srow is not None and pd.notna(srow["avg_val"])) else None,
            "min": float(srow["min_val"]) if (srow is not None and pd.notna(srow["min_val"])) else None,
            "max": float(srow["max_val"]) if (srow is not None and pd.notna(srow["max_val"])) else None,
            "confidence": float(srow["avg_confidence"]) if (srow is not None and pd.notna(srow["avg_confidence"])) else None,
        }
        by_lower[tm_row["tag_name"].strip().lower()] = rec

    return {n: by_lower[n.strip().lower()] for n in names if n.strip().lower() in by_lower}


def get_simultaneous_sum_peak(report_date: date, tag_names: Iterable[str]) -> float | None:
    """Compute MAX(SUM(tag_value)) across timestamps in [date-1 07:00, date 07:00)."""
    names = list(dict.fromkeys(tag_names))
    if not names:
        return None
    placeholders = ", ".join(["%s"] * len(names))
    tm_df = query_df(f"SELECT tag_id FROM tag_master WHERE tag_name IN ({placeholders});", names)
    if tm_df.empty:
        return None
    tag_ids = [int(tid) for tid in tm_df["tag_id"].tolist()]
    end_dt = datetime.combine(report_date, datetime.min.time()) + timedelta(hours=7)
    start_dt = end_dt - timedelta(days=1)
    id_ph = ", ".join(["%s"] * len(tag_ids))
    df = query_df(
        f"""
        SELECT MAX(ts_sum) AS peak_val FROM (
            SELECT reading_timestamp, SUM(tag_value) AS ts_sum
            FROM tag_readings
            WHERE tag_id IN ({id_ph})
              AND reading_timestamp >= %s
              AND reading_timestamp < %s
            GROUP BY reading_timestamp
        ) t;
        """,
        [*tag_ids, start_dt, end_dt],
    )
    if df.empty or pd.isna(df.loc[0, "peak_val"]):
        return None
    return float(df.loc[0, "peak_val"])


def get_tag_timeseries(report_date: date, tag_name: str) -> pd.DataFrame:
    """Fetch 10-minute PHD readings for a single tag in [date-1 07:00, date 07:00)."""
    tm_df = query_df("SELECT tag_id, tag_name FROM tag_master WHERE tag_name = %s LIMIT 1;", [tag_name])
    if tm_df.empty:
        return pd.DataFrame(columns=["reading_timestamp", "tag_value", "confidence"])
    tid = int(tm_df.loc[0, "tag_id"])
    end_dt = datetime.combine(report_date, datetime.min.time()) + timedelta(hours=7)
    start_dt = end_dt - timedelta(days=1)
    return query_df(
        """
        SELECT reading_timestamp, tag_value, confidence
        FROM tag_readings
        WHERE tag_id = %s
          AND reading_timestamp >= %s
          AND reading_timestamp < %s
        ORDER BY reading_timestamp;
        """,
        [tid, start_dt, end_dt],
    )
