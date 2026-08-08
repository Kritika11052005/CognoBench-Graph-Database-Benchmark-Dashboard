"""
cognodb_client.py — CognoDB Cloud client (Bolt/Cypher).
"""

import os
from .bolt_client import BoltClient


def _require(key: str) -> str:
    val = os.environ.get(key, "").strip().strip("'\"")
    if not val:
        raise EnvironmentError(f"Missing required env var: {key}")
    return val


class CognoDBClient(BoltClient):
    """CognoDB Cloud — connects via Bolt using the neo4j driver."""

    def __init__(self):
        super().__init__(
            uri=_require("COGNODB_URI"),
            user=_require("COGNODB_USER"),
            password=_require("COGNODB_PASSWORD"),
            database=None,  # CognoDB uses default database
            name="CognoDB",
        )
