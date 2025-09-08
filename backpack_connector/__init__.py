"""
Backpack Connector

Public API:
- `Client` – main HTTP client and accessors to sub-clients.
"""

from .client import Client

__all__ = ["Client"]

__version__ = "0.1.0"
