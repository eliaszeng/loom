"""Data ingestion layer with pluggable collectors."""

from loom.data.ingestion.akshare_collector import AkshareCollector
from loom.data.ingestion.base import BaseCollector

__all__ = [
    "AkshareCollector",
    "BaseCollector",
]
