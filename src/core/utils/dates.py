# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: dates.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Utility: Date & Time Helpers
- UTC normalization
- Safe parsing
- Range generation
"""

from datetime import datetime, timedelta, date
import pytz

UTC = pytz.UTC

def utc_now():
    return datetime.utcnow().replace(tzinfo=UTC)

def to_utc(dt: datetime):
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)

def parse_date(s: str):
    return datetime.strptime(s, '%Y-%m-%d').date()

def daterange(start: date, end: date):
    cur = start
    while cur <= end:
        yield cur
        cur += timedelta(days=1)
