"""
falkordb_client.py — FalkorDB Cloud client (Cypher dialect over Redis protocol).

Uses the official falkordb-py package which connects via host/port/password
(NOT a URI string).
"""

import os
from typing import Dict, Optional

from falkordb import FalkorDB

from .base_client import GraphClient, QueryResult


def _require(key: str) -> str:
    val = os.environ.get(key, "").strip().strip("'\"")
    if not val:
        raise EnvironmentError(f"Missing required env var: {key}")
    return val


class FalkorDBClient(GraphClient):
    """
    FalkorDB Cloud — Redis-based graph DB speaking a Cypher dialect.
    Connects via host:port with password auth; selects a named graph.
    """

    GRAPH_NAME = "cognobench"

    def __init__(self):
        self._host = _require("FALKORDB_HOST")
        self._port = int(_require("FALKORDB_PORT"))
        self._password = _require("FALKORDB_PASSWORD")
        self._username = os.environ.get("FALKORDB_USER", "").strip().strip("'\"") or None
        self._fdb = None
        self._graph = None

    @property
    def platform_name(self) -> str:
        return "FalkorDB"

    def connect(self) -> None:
        for ssl in [True, False]:
            try:
                self._fdb = FalkorDB(
                    host=self._host,
                    port=self._port,
                    username=self._username,
                    password=self._password,
                    ssl=ssl,
                    socket_connect_timeout=5.0,
                    socket_timeout=10.0,
                )
                self._graph = self._fdb.select_graph(self.GRAPH_NAME)
                self._graph.query("RETURN 1")
                print(f"  [FalkorDB] Connected to {self._host}:{self._port}, graph: {self.GRAPH_NAME}")
                return
            except Exception as e:
                if not ssl:
                    raise e

    def run_query(self, query: str, params: Optional[Dict] = None) -> QueryResult:
        try:
            result = self._graph.query(query, params=params or {})
            records = []
            if result.result_set:
                header = result.header if hasattr(result, "header") else []
                for row in result.result_set:
                    if header:
                        records.append(dict(zip(header, row)))
                    else:
                        records.append({"_row": row})
            return QueryResult(
                records=records,
                summary={
                    "internal_execution_time": getattr(result, "run_time_ms", None),
                    "nodes_created": getattr(result, "nodes_created", 0),
                    "relationships_created": getattr(result, "relationships_created", 0),
                },
            )
        except Exception as e:
            return QueryResult(error=str(e))

    def run_read_only(self, query: str, params: Optional[Dict] = None) -> QueryResult:
        try:
            result = self._graph.ro_query(query, params=params or {})
            records = []
            if result.result_set:
                header = result.header if hasattr(result, "header") else []
                for row in result.result_set:
                    if header:
                        records.append(dict(zip(header, row)))
                    else:
                        records.append({"_row": row})
            return QueryResult(
                records=records,
                summary={
                    "internal_execution_time": getattr(result, "run_time_ms", None),
                },
            )
        except Exception as e:
            return QueryResult(error=str(e))

    def close(self) -> None:
        # falkordb-py doesn't expose an explicit close method on FalkorDB,
        # but we can close the underlying Redis connection
        try:
            if self._fdb and hasattr(self._fdb, "connection"):
                self._fdb.connection.close()
        except Exception:
            pass
        self._fdb = None
        self._graph = None
        print(f"  [FalkorDB] Connection closed")
