"""
footprint_bench.py — Storage / memory footprint collection.

Queries each platform's API/commands for size metrics where available.
Marks 'not_observable' where the API doesn't expose the data.
"""

from typing import List

from scripts.db_clients.base_client import GraphClient
from scripts.db_clients.arango_client import ArangoClient
from scripts.db_clients.falkordb_client import FalkorDBClient
from scripts.db_clients.bolt_client import BoltClient
from scripts.benchmarks.bench_utils import BenchmarkResult


def run_footprint_bench(client: GraphClient) -> List[BenchmarkResult]:
    """Collect storage/memory footprint metrics from the given platform."""
    metric = "footprint"
    print(f"\n  [{client.platform_name}] Collecting footprint metrics...")

    if isinstance(client, ArangoClient):
        return _arango_footprint(client)
    elif isinstance(client, FalkorDBClient):
        return _falkordb_footprint(client)
    else:
        return _bolt_footprint(client)


def _bolt_footprint(client: BoltClient) -> List[BenchmarkResult]:
    """
    Try to get storage info from Bolt-based DBs.
    AuraDB free tier and Memgraph may not expose these.
    """
    platform = client.platform_name
    metadata = {}

    # Try db.store.size (Neo4j / CognoDB)
    queries_to_try = [
        ("CALL dbms.queryJmx('org.neo4j:instance=kernel#0,name=Store sizes') YIELD attributes RETURN attributes", "jmx_store"),
        ("CALL apoc.monitor.store() YIELD totalStoreSize RETURN totalStoreSize", "apoc_store"),
    ]

    # Memgraph: SHOW STORAGE INFO
    if platform == "Memgraph":
        queries_to_try = [
            ("SHOW STORAGE INFO", "storage_info"),
        ]

    for query, label in queries_to_try:
        try:
            result = client.run_read_only(query)
            if result.records:
                metadata[label] = result.records
                break
        except Exception:
            continue

    if not metadata:
        metadata["not_observable"] = True
        metadata["reason"] = f"{platform} free tier does not expose storage metrics via API"

    return [BenchmarkResult(
        platform=platform,
        metric="footprint",
        status="ok" if metadata.get("not_observable") is not True else "not_observable",
        metadata=metadata,
    )]


def _arango_footprint(client: ArangoClient) -> List[BenchmarkResult]:
    """Get ArangoDB collection statistics."""
    metadata = {}
    try:
        db = client.get_db()
        for col_name in ["persons", "friendships"]:
            if db.has_collection(col_name):
                col = db.collection(col_name)
                stats = col.statistics()
                metadata[col_name] = {
                    "count": stats.get("count", 0),
                    "size_bytes": stats.get("documents_size", 0),
                    "indexes_size_bytes": stats.get("indexes", {}).get("size", 0) if isinstance(stats.get("indexes"), dict) else 0,
                }
    except Exception as e:
        metadata["not_observable"] = True
        metadata["reason"] = str(e)

    return [BenchmarkResult(
        platform="ArangoDB",
        metric="footprint",
        status="ok" if "not_observable" not in metadata else "not_observable",
        metadata=metadata,
    )]


def _falkordb_footprint(client: FalkorDBClient) -> List[BenchmarkResult]:
    """Try GRAPH.INFO or similar FalkorDB commands."""
    metadata = {}
    try:
        # FalkorDB exposes some graph info
        result = client.run_read_only(
            "MATCH (n) RETURN count(n) AS node_count"
        )
        if result.records:
            metadata["node_count"] = result.records[0].get("node_count", 0)

        result2 = client.run_read_only(
            "MATCH ()-[r]->() RETURN count(r) AS edge_count"
        )
        if result2.records:
            metadata["edge_count"] = result2.records[0].get("edge_count", 0)

        # Storage size not directly observable via Cypher on FalkorDB
        metadata["storage_size"] = "not_observable"
        metadata["reason"] = "FalkorDB does not expose storage size via Cypher queries"

    except Exception as e:
        metadata["not_observable"] = True
        metadata["reason"] = str(e)

    return [BenchmarkResult(
        platform="FalkorDB",
        metric="footprint",
        status="partial",
        metadata=metadata,
    )]
