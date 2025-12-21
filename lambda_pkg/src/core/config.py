# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: config.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Hybrid Configuration Loader
- Supports local execution (.env)
- Supports AWS Lambda (environment variables)
- Detects AWS SSM Parameter Store when available
"""

import os
from pathlib import Path

try:
    import boto3
except ImportError:
    boto3 = None

class Config:
    _cache = {}

    @staticmethod
    def get(key: str, default=None):
        # Cache hit
        if key in Config._cache:
            return Config._cache[key]

        # 1. AWS Lambda / environment variable
        if key in os.environ:
            Config._cache[key] = os.environ[key]
            return os.environ[key]

        # 2. Local .env file
        env_path = Path('.env')
        if env_path.exists():
            with open(env_path, 'r') as f:
                for line in f:
                    if line.strip().startswith(f"{key}="):
                        value = line.strip().split('=', 1)[1]
                        Config._cache[key] = value
                        return value

        # 3. AWS SSM Parameter Store (if available)
        if boto3:
            try:
                ssm = boto3.client('ssm')
                param = ssm.get_parameter(Name=key, WithDecryption=True)
                value = param.get('Parameter', {}).get('Value')
                if value:
                    Config._cache[key] = value
                    return value
            except Exception:
                pass

        return default

    @staticmethod
    def require(key: str):
        value = Config.get(key)
        if value is None:
            raise RuntimeError(f"Missing required configuration key: {key}")
        return value
