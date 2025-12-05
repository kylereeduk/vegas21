# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: deploy_lambdas.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Lambda Deployment Utility
- Zips Lambda folders
- Uploads code to AWS Lambda
- Updates configuration (env vars, SQS, SNS)
"""

import os
import zipfile
import boto3
from vegas21.src.core.logging import log
from vegas21.src.core.config import Config

lambda_client = boto3.client('lambda')

LAMBDA_DIRS = {
    'ingestion_router': 'aws/lambda_ingestion_router.py',
    'ingest_daily': 'aws/lambda_ingest_daily.py',
    'ingest_intraday': 'aws/lambda_ingest_intraday.py',
    'ingest_fundamentals': 'aws/lambda_ingest_fundamentals.py',
    'portfolio_sync': 'aws/lambda_portfolio_sync.py',
    'tv_webhook': 'aws/lambda_tv_ig_webhook.py'
}

def zip_lambda(source_path, zip_path):
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.write(source_path, os.path.basename(source_path))
    return zip_path

def update_lambda(name, zip_file):
    with open(zip_file, 'rb') as f:
        lambda_client.update_function_code(FunctionName=name, ZipFile=f.read())
    log('lambda_updated', function=name)

def deploy():
    log('deploy_lambdas_start')
    for function, src in LAMBDA_DIRS.items():
        zip_path = f"/tmp/{function}.zip"
        zip_lambda(src, zip_path)
        update_lambda(function, zip_path)
    log('deploy_lambdas_complete')
    return {'status': 'ok', 'functions': list(LAMBDA_DIRS.keys())}
