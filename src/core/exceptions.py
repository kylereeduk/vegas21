# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E | Oath: Through every line, leave the world lighter than before.
# Project: Vegas 2.1 | File: exceptions.py | Author: Kyle × Guru | Version: 2.1 | Date: 2025-12-04

"""
Vegas 2.1 Exception Hierarchy
- Centralised exception model
- Used across all services, jobs, and lambdas
"""

class VegasError(Exception):
    """Base class for all Vegas exceptions."""
    pass

class ConfigError(VegasError):
    """Missing or invalid configuration."""
    pass

class DatabaseError(VegasError):
    """Database connection or execution failure."""
    pass

class APICallError(VegasError):
    """API request failed (FMP, IG, etc.)."""
    pass

class MigrationError(VegasError):
    """Schema migration failure."""
    pass

class IntegrityError(VegasError):
    """Data integrity violation."""
    pass
