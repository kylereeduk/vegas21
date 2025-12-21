# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: s3_report_writer.py | Version: 2.2 (ISIN-first)

"""
S3 Report Writer (Vegas 2.2)
- Calls the master S3Exporter (s3_export.py)
- Uploads portfolio + strategy + narratives reports to AWS
- ISIN-first, correct S3 folder layout
"""

import datetime
from src.core.logging import log
from src.reports.s3_export import S3Exporter


def write_reports():
    exporter = S3Exporter()

    result = exporter.run_export()

    log(
        "s3_reports_written",
        portfolio=result["portfolio"]["uploaded_to"],
        strategy=result["strategy"]["uploaded_to"],
        narratives=result["narratives"]["uploaded_to"],
    )

    return {
        "status": "ok",
        "uploaded": result
    }
