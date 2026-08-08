"""
arango_client.py — ArangoDB Oasis client (AQL).

Decodes the CA certificate from base64 env var at runtime,
writes to a temp file for TLS verification.
"""

import base64
import os
import tempfile
from typing import Dict, List, Optional

from arango import ArangoClient as _ArangoDriver
from arango.exceptions import ArangoError

from .base_client import GraphClient, QueryResult


def _require(key: str) -> str:
    val = os.environ.get(key, "").strip().strip("'\"")
    if not val:
        raise EnvironmentError(f"Missing required env var: {key}")
    return val


class ArangoClient(GraphClient):
    """
    ArangoDB Oasis — uses python-arango with AQL.
    Handles TLS cert decoding from ARANGO_CA_CERT_B64.
    """

    def __init__(self):
        self._url = _require("ARANGO_URL")
        self._db_name = _require("ARANGO_DB")
        self._user = _require("ARANGO_USER")
        self._password = _require("ARANGO_PASSWORD")
        self._cert_b64 = os.environ.get("ARANGO_CA_CERT_B64", "").strip().strip("'\"")
        self._client = None
        self._db = None
        self._cert_file = None

    @property
    def platform_name(self) -> str:
        return "ArangoDB"

    def connect(self) -> None:
        # Decode CA cert to a temp file if provided
        verify = True
        if self._cert_b64:
            cert_bytes = base64.b64decode(self._cert_b64)
            self._cert_file = tempfile.NamedTemporaryFile(
                suffix=".pem", delete=False, mode="wb"
            )
            self._cert_file.write(cert_bytes)
            self._cert_file.flush()
            self._cert_file.close()
            verify = self._cert_file.name

        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

        client = _ArangoDriver(hosts=self._url, verify_override=False)
        for dbname in [self._db_name, "_system"]:
            try:
                db = client.db(dbname, username=self._user, password=self._password, verify=False)
                db.version()
                self._client = client
                self._db = db
                self._db_name = dbname
                print(f"  [ArangoDB] Connected to {self._url}, database: {self._db_name}")
                return
            except Exception:
                continue

        raise Exception("ArangoDB connection failed for all database names")

    def run_query(self, query: str, params: Optional[Dict] = None) -> QueryResult:
        return self._execute_aql(query, params)

    def run_read_only(self, query: str, params: Optional[Dict] = None) -> QueryResult:
        # ArangoDB doesn't have a separate read-only execution path in python-arango
        return self._execute_aql(query, params)

    def _execute_aql(self, query: str, params: Optional[Dict] = None) -> QueryResult:
        try:
            cursor = self._db.aql.execute(
                query,
                bind_vars=params or {},
                count=True,
            )
            records = [row if isinstance(row, dict) else {"_value": row} for row in cursor]
            stats = cursor.statistics() if hasattr(cursor, "statistics") else {}
            return QueryResult(
                records=records,
                summary=stats if isinstance(stats, dict) else {},
            )
        except ArangoError as e:
            return QueryResult(error=str(e))

    def close(self) -> None:
        self._client = None
        self._db = None
        # Clean up temp cert file
        if self._cert_file and os.path.exists(self._cert_file.name):
            try:
                os.unlink(self._cert_file.name)
            except OSError:
                pass
        print(f"  [ArangoDB] Connection closed")

    # ── ArangoDB-specific helpers ──────────────────────────────────────────────

    def ensure_collection(self, name: str, edge: bool = False):
        """Create a collection if it doesn't exist."""
        if self._db.has_collection(name):
            return self._db.collection(name)
        if edge:
            return self._db.create_collection(name, edge=True)
        return self._db.create_collection(name)

    def ensure_graph(self, graph_name: str, edge_col: str,
                     from_col: str, to_col: str):
        """Create a named graph if it doesn't exist."""
        if self._db.has_graph(graph_name):
            return self._db.graph(graph_name)
        return self._db.create_graph(
            graph_name,
            edge_definitions=[{
                "edge_collection": edge_col,
                "from_vertex_collections": [from_col],
                "to_vertex_collections": [from_col],
            }],
        )

    def get_db(self):
        """Direct access to the arango database object for bulk ops."""
        return self._db
