# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: deploy_lambdas.py | Version: 2.2

"""
AWS Lambda Deployment Utility (Vegas 2.2)
- Packages and updates ALL Vegas Lambda functions
- Ensures consistent deployment across ingestion, backfill, cleanup, routing & IG execution
"""

import os
import zipfile
import boto3
from src.core.logging import log

lambda_client = boto3.client("lambda")

# ---------------------------------------------------------
# MASTER LIST OF LAMBDAS IN VEGAS 2.2
# ---------------------------------------------------------
LAMBDA_MAP = {
    "ingestion_router":        "aws/lambda_ingestion_router.py",
    "ingest_daily":            "aws/lambda_ingest_daily.py",
    "ingest_intraday":         "aws/lambda_ingest_intraday.py",
    "ingest_fundamentals":     "aws/lambda_ingest_fundamentals.py",
    "portfolio_sync":          "aws/lambda_portfolio_sync.py",
    "tv_webhook":              "aws/lambda_tv_ig_webhook.py",
    "backfill_daily":          "aws/lambda_backfill_daily.py",
    "cleanup_intraday":        "aws/lambda_cleanup_intraday.py",
    "health_check":            "aws/lambda_health_check.py",
}

# Optional Lambdas (only deployed if present)
OPTIONAL = {
    "backfill_intraday":       "aws/lambda_backfill_intraday.py",
    "backfill_fundamentals":   "aws/lambda_backfill_fundamentals.py",
    "cleanup_daily":           "aws/lambda_cleanup_daily.py",
    "cleanup_portfolio":       "aws/lambda_cleanup_portfolio.py",
}


# ---------------------------------------------------------
# ZIP CREATION
# ---------------------------------------------------------
def zip_lambda(src_path, zip_path):
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(src_path, os.path.basename(src_path))
    return zip_path


# ---------------------------------------------------------
# DEPLOY FUNCTION
# ---------------------------------------------------------
def deploy_lambda(name, zip_file):
    with open(zip_file, "rb") as f:
        lambda_client.update_function_code(
            FunctionName=name,
            ZipFile=f.read()
        )
    log("lambda_updated", function=name)


# ---------------------------------------------------------
# MAIN DEPLOY PIPELINE
# ---------------------------------------------------------
def deploy():
    log("deploy_lambdas_start")

    deployed = []

    # 1. Core Lambdas
    for function, src in LAMBDA_MAP.items():
        zip_path = f"/tmp/{function}.zip"
        zip_lambda(src, zip_path)
        deploy_lambda(function, zip_path)
        deployed.append(function)

    # 2. Optional Lambdas
    for function, src in OPTIONAL.items():
        if os.path.exists(src):
            zip_path = f"/tmp/{function}.zip"
            zip_lambda(src, zip_path)
            deploy_lambda(function, zip_path)
            deployed.append(function)

    log("deploy_lambdas_complete", functions=deployed)
    return {"status": "ok", "functions": deployed}
