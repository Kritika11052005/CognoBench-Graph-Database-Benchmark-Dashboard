"""
memgraph_client.py — Memgraph Cloud client (Bolt/Cypher).
"""

import os
from .bolt_client import BoltClient


def _require(key: str) -> str:
    val = os.environ.get(key, "").strip().strip("'\"")
    if not val:
        raise EnvironmentError(f"Missing required env var: {key}")
    return val


class MemgraphClient(BoltClient):
    """Memgraph Cloud — connects via Bolt using the neo4j driver."""

    def __init__(self):
        host = _require("MEMGRAPH_HOST")
        port = _require("MEMGRAPH_PORT")
        # Memgraph Cloud typically uses bolt+ssc:// for self-signed certs
        uri = f"bolt+ssc://{host}:{port}"

        super().__init__(
            uri=uri,
            user=_require("MEMGRAPH_USERNAME"),
            password=_require("MEMGRAPH_PASSWORD"),
            database=None,
            name="Memgraph",
        )
        self._host = host
        self._port = port

    def connect(self) -> None:
        passwords = [self._password]
        schemes = ["bolt+ssc", "bolt+s", "bolt"]
        users = [self._user, "", "memgraph"]

        last_error = None
        for scheme in schemes:
            for user in users:
                try:
                    uri = f"{scheme}://{self._host}:{self._port}"
                    self._uri = uri
                    self._user = user
                    super().connect()
                    return
                except Exception as e:
                    last_error = e

        raise last_error
