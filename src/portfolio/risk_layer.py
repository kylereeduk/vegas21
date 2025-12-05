# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: risk_layer.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Portfolio Risk Layer
- Enforces max exposure
- Enforces per‑trade limits
- Blocks oversized orders
"""

from vegas21.src.core.logging import log
from vegas21.src.core.exceptions import APICallError

MAX_EXPOSURE = 50000  # £
MAX_TRADE_SIZE = 5    # £ per point

def check_trade(epic: str, direction: str, size: float, level: float):
    if size > MAX_TRADE_SIZE:
        log('risk_block_size', epic=epic, size=size)
        raise APICallError('Trade size exceeds limit')

    exposure = size * level
    if exposure > MAX_EXPOSURE:
        log('risk_block_exposure', epic=epic, exposure=exposure)
        raise APICallError('Exposure exceeds limit')

    return {'ok': True, 'exposure': exposure}
