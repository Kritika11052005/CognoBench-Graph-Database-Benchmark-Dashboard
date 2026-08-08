"""
neo4j_client.py — Neo4j AuraDB client (Bolt/Cypher).
"""

import os
from .bolt_client import BoltClient


def _require(key: str) -> str:
    val = os.environ.get(key, "").strip().strip("'\"")
    if not val:
        raise EnvironmentError(f"Missing required env var: {key}")
    return val


class Neo4jClient(BoltClient):
    """Neo4j AuraDB — connects via Bolt using the neo4j driver."""

    def __init__(self):
        super().__init__(
            uri=_require("NEO4J_URI"),
            user=_require("NEO4J_USERNAME"),
            password=_require("NEO4J_PASSWORD"),
            database=os.environ.get("NEO4J_DATABASE", "").strip().strip("'\"") or None,
            name="Neo4j",
        )
