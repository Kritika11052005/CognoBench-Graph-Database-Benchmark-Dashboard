"""
base_client.py — Abstract base class for all graph database clients.

Every platform-specific client must implement this interface so that
benchmark code remains platform-agnostic.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class QueryResult:
    """Uniform result wrapper returned by every client."""
    records: List[Dict[str, Any]] = field(default_factory=list)
    summary: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class GraphClient(ABC):
    """Abstract interface that every platform client must implement."""

    @property
    @abstractmethod
    def platform_name(self) -> str:
        """Human-readable platform identifier (e.g. 'CognoDB')."""
        ...

    @abstractmethod
    def connect(self) -> None:
        """Establish connection. Must raise on failure."""
        ...

    @abstractmethod
    def run_query(self, query: str, params: Optional[Dict] = None) -> QueryResult:
        """Execute a read-write query."""
        ...

    @abstractmethod
    def run_read_only(self, query: str, params: Optional[Dict] = None) -> QueryResult:
        """Execute a read-only query (where the driver supports it)."""
        ...

    @abstractmethod
    def close(self) -> None:
        """Close the connection / driver."""
        ...

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False
