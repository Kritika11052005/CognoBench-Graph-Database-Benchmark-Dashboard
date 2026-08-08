"""
bolt_client.py — Shared Bolt/Cypher client for CognoDB, Neo4j, and Memgraph.

Uses the official `neo4j` Python driver. Subclasses only differ in config.
"""

import os
from typing import Dict, Optional

from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError

from .base_client import GraphClient, QueryResult


class BoltClient(GraphClient):
    """
    Generic Bolt-protocol client. CognoDB, Neo4j AuraDB, and Memgraph Cloud
    all speak Bolt + Cypher (or close variants), so this single implementation
    covers all three — subclasses just supply different credentials.
    """

    def __init__(self, uri: str, user: str, password: str,
                 database: Optional[str] = None, name: str = "BoltClient"):
        self._uri = uri
        self._user = user
        self._password = password
        self._database = database
        self._name = name
        self._driver = None

    @property
    def platform_name(self) -> str:
        return self._name

    def connect(self) -> None:
        self._driver = GraphDatabase.driver(
            self._uri,
            auth=(self._user, self._password),
        )
        self._driver.verify_connectivity()
        print(f"  [{self._name}] Connected to {self._uri}")

    def run_query(self, query: str, params: Optional[Dict] = None) -> QueryResult:
        try:
            records, summary, _ = self._driver.execute_query(
                query,
                parameters_=params or {},
                database_=self._database,
            )
            return QueryResult(
                records=[dict(r) for r in records],
                summary={
                    "result_available_after": getattr(summary, "result_available_after_ms", None),
                    "result_consumed_after": getattr(summary, "result_consumed_after_ms", None),
                },
            )
        except Neo4jError as e:
            return QueryResult(error=str(e))

    def run_read_only(self, query: str, params: Optional[Dict] = None) -> QueryResult:
        try:
            records, summary, _ = self._driver.execute_query(
                query,
                parameters_=params or {},
                database_=self._database,
                routing_="r",
            )
            return QueryResult(
                records=[dict(r) for r in records],
                summary={
                    "result_available_after": getattr(summary, "result_available_after_ms", None),
                    "result_consumed_after": getattr(summary, "result_consumed_after_ms", None),
                },
            )
        except Neo4jError as e:
            return QueryResult(error=str(e))

    def close(self) -> None:
        if self._driver:
            self._driver.close()
            self._driver = None
            print(f"  [{self._name}] Connection closed")
