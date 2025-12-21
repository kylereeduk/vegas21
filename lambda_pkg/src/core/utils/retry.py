# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: retry.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Utility: Retry Logic
- Safe exponential backoff
- Optional jitter
- Exception filtering
"""

import time
import random
from typing import Callable, Type, Tuple

def retry(
    attempts: int = 3,
    delay: float = 0.5,
    backoff: float = 2.0,
    jitter: float = 0.1,
    exceptions: Tuple[Type[Exception], ...] = (Exception,)
):
    def decorator(func: Callable):
        def wrapper(*args, **kwargs):
            _delay = delay
            for attempt in range(1, attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == attempts:
                        raise
                    time.sleep(_delay + random.uniform(0, jitter))
                    _delay *= backoff
        return wrapper
    return decorator
