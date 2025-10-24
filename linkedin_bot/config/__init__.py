"""
Configuration package initializer.
Loads environment variables from a project-level .env if present.
"""
from __future__ import annotations
from pathlib import Path

try:
    from dotenv import load_dotenv
    # Load .env from project root (one level above this package)
    project_root = Path(__file__).resolve().parents[1]
    load_dotenv(dotenv_path=project_root / ".env", override=False)
except Exception:
    # dotenv is optional at runtime; skip if unavailable
    pass

__all__ = []

