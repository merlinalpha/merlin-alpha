"""Merlin Alpha Python Client — Financial data, as filed (~38,000 global stocks, official filings & ETFs)."""
from .client import MerlinAPIError, MerlinClient

__all__ = ["MerlinClient", "MerlinAPIError"]
__version__ = "0.2.0"
