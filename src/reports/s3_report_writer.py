# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: s3_report_writer.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
S3 Report Writer
- Uploads portfolio, Q-scores, universes, alerts to AWS S3
- Ensures clean folder layout
"""

import boto3
from vegas21.src.core.logging import log
from vegas21.src.core.config import Config
from vegas21.src.reports.portfolio_exporter import export as export_portfolio

s3 = boto3.client('s3')
BUCKET = Config.require('S3_REPORT_BUCKET')

def _upload(key: str, body: str):
    s3.put_object(Bucket=BUCKET, Key=key, Body=body.encode('utf-8'))
    log('s3_upload', key=key)

def write_portfolio():
    data = export_portfolio()
    _upload('portfolio/portfolio.json', data['json'])
    _upload('portfolio/portfolio.csv', data['csv'])
    return {'status': 'ok', 'rows': len(data['rows'])}
