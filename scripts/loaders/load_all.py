"""
load_all.py — Generic bulk-loader that reads processed CSVs and loads into any platform.

Creates the same indexes on every platform where supported.
Returns ingest metrics for results.json.
"""

import csv
import os
import time
from typing import Dict, List, Any

from scripts.db_clients.base_client import GraphClient
from scripts.db_clients.arango_client import ArangoClient
from scripts.db_clients.falkordb_client import FalkorDBClient

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "processed")
BATCH_SIZE = 5000  # rows per transaction batch


def _read_csv(filename: str) -> List[Dict[str, str]]:
    """Read a CSV file and return a list of dicts."""
    path = os.path.join(DATA_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def _safe_int(val: str, default: int = 0) -> int:
    try:
        return int(val)
    except (ValueError, TypeError):
        return default


def load_platform(client: GraphClient) -> Dict[str, Any]:
    """
    Load nodes and edges from processed CSVs into the given platform.
    Creates indexes, times the operation, returns metrics.
    """
    platform = client.platform_name
    print(f"\n{'='*60}")
    print(f"  LOADING DATA -> {platform}")
    print(f"{'='*60}")

    nodes = _read_csv("nodes.csv")
    edges = _read_csv("edges.csv")
    print(f"  Read {len(nodes):,} nodes and {len(edges):,} edges from CSV")

    start = time.time()

    if isinstance(client, ArangoClient):
        _load_arango(client, nodes, edges)
    elif isinstance(client, FalkorDBClient):
        _load_falkordb(client, nodes, edges)
    else:
        _load_bolt(client, nodes, edges)

    load_time = time.time() - start

    result = {
        "platform": platform,
        "nodes_loaded": len(nodes),
        "edges_loaded": len(edges),
        "load_time_seconds": round(load_time, 2),
        "nodes_per_sec": round(len(nodes) / load_time, 1) if load_time > 0 else 0,
        "edges_per_sec": round(len(edges) / load_time, 1) if load_time > 0 else 0,
    }

    print(f"\n  [OK] {platform}: {len(nodes):,} nodes, {len(edges):,} edges in {load_time:.1f}s")
    print(f"    Throughput: {result['nodes_per_sec']:,.0f} nodes/s, {result['edges_per_sec']:,.0f} edges/s")
    return result


# ── Bolt/Cypher Loader (CognoDB, Neo4j, Memgraph) ─────────────────────────────

def _load_bolt(client: GraphClient, nodes: List[Dict], edges: List[Dict]):
    """Batch-load via Cypher UNWIND + MERGE."""
    # Clear existing data
    print(f"  [{client.platform_name}] Clearing existing data...")
    client.run_query("MATCH (n:Person) DETACH DELETE n RETURN count(n) AS cnt")

    # Load nodes in batches
    print(f"  [{client.platform_name}] Loading nodes...")
    for i in range(0, len(nodes), BATCH_SIZE):
        batch = nodes[i:i + BATCH_SIZE]
        params = []
        for n in batch:
            params.append({
                "id": _safe_int(n["id"]),
                "public": _safe_int(n.get("public", "0")),
                "completion_pct": _safe_int(n.get("completion_pct", "0")),
                "gender": _safe_int(n.get("gender", "0")),
                "region": n.get("region", ""),
                "age": _safe_int(n.get("age", "0")),
            })
        client.run_query(
            "UNWIND $batch AS row "
            "CREATE (n:Person {id: row.id, public: row.public, "
            "completion_pct: row.completion_pct, gender: row.gender, "
            "region: row.region, age: row.age}) "
            "RETURN count(n) AS cnt",
            {"batch": params},
        )
        if (i // BATCH_SIZE) % 5 == 0:
            print(f"    Nodes: {min(i + BATCH_SIZE, len(nodes)):,}/{len(nodes):,}")

    # Create indexes BEFORE loading edges so node MATCH lookups are indexed
    print(f"  [{client.platform_name}] Creating indexes...")
    _create_bolt_indexes(client)

    # Load edges in batches
    print(f"  [{client.platform_name}] Loading edges...")
    for i in range(0, len(edges), BATCH_SIZE):
        batch = edges[i:i + BATCH_SIZE]
        params = [{"src": _safe_int(e["source_id"]), "dst": _safe_int(e["target_id"])} for e in batch]
        client.run_query(
            "UNWIND $batch AS row "
            "MATCH (a:Person {id: row.src}), (b:Person {id: row.dst}) "
            "CREATE (a)-[:FRIEND_OF]->(b) "
            "RETURN count(a) AS cnt",
            {"batch": params},
        )
        if (i // BATCH_SIZE) % 2 == 0 or (i + BATCH_SIZE) >= len(edges):
            print(f"    Edges: {min(i + BATCH_SIZE, len(edges)):,}/{len(edges):,}")


def _create_bolt_indexes(client: GraphClient):
    """Create indexes for Bolt-compatible platforms."""
    indexes = [
        "CREATE INDEX IF NOT EXISTS FOR (n:Person) ON (n.id)",
        "CREATE INDEX IF NOT EXISTS FOR (n:Person) ON (n.age)",
        "CREATE INDEX IF NOT EXISTS FOR (n:Person) ON (n.region)",
    ]
    # Memgraph uses a different index syntax
    if client.platform_name == "Memgraph":
        indexes = [
            "CREATE INDEX ON :Person(id)",
            "CREATE INDEX ON :Person(age)",
            "CREATE INDEX ON :Person(region)",
        ]
    for idx_query in indexes:
        try:
            client.run_query(idx_query)
        except Exception as e:
            print(f"    Index warning: {e}")

    if client.platform_name in ("Neo4j", "CognoDB"):
        try:
            client.run_query("CALL db.awaitIndexes(300)")
        except Exception:
            pass


# ── ArangoDB Loader ────────────────────────────────────────────────────────────

def _load_arango(client: ArangoClient, nodes: List[Dict], edges: List[Dict]):
    """Bulk-load via python-arango collection APIs."""
    db = client.get_db()

    # Ensure graph and collections exist (drop old data)
    if db.has_graph("cognobench"):
        db.delete_graph("cognobench", drop_collections=True, ignore_missing=True)
    for col_name in ["persons", "friendships"]:
        if db.has_collection(col_name):
            db.delete_collection(col_name, ignore_missing=True)

    persons_col = db.create_collection("persons")
    friends_col = db.create_collection("friendships", edge=True)

    # Load nodes
    print(f"  [ArangoDB] Loading nodes...")
    node_docs = []
    for n in nodes:
        node_docs.append({
            "_key": str(n["id"]),
            "id": _safe_int(n["id"]),
            "public": _safe_int(n.get("public", "0")),
            "completion_pct": _safe_int(n.get("completion_pct", "0")),
            "gender": _safe_int(n.get("gender", "0")),
            "region": n.get("region", ""),
            "age": _safe_int(n.get("age", "0")),
        })

    for i in range(0, len(node_docs), BATCH_SIZE):
        batch = node_docs[i:i + BATCH_SIZE]
        persons_col.insert_many(batch, overwrite=True, silent=True)
        if (i // BATCH_SIZE) % 5 == 0:
            print(f"    Nodes: {min(i + BATCH_SIZE, len(node_docs)):,}/{len(node_docs):,}")

    # Load edges
    print(f"  [ArangoDB] Loading edges...")
    edge_docs = []
    for e in edges:
        edge_docs.append({
            "_from": f"persons/{e['source_id']}",
            "_to": f"persons/{e['target_id']}",
            "rel_type": "FRIEND_OF",
        })

    for i in range(0, len(edge_docs), BATCH_SIZE):
        batch = edge_docs[i:i + BATCH_SIZE]
        friends_col.insert_many(batch, overwrite=True, silent=True)
        if (i // BATCH_SIZE) % 2 == 0 or (i + BATCH_SIZE) >= len(edge_docs):
            print(f"    Edges: {min(i + BATCH_SIZE, len(edge_docs)):,}/{len(edge_docs):,}")

    # Create indexes
    print(f"  [ArangoDB] Creating indexes...")
    persons_col.add_persistent_index(fields=["id"], unique=True)
    persons_col.add_persistent_index(fields=["age"])
    persons_col.add_persistent_index(fields=["region"])

    # Create named graph
    client.ensure_graph("cognobench", "friendships", "persons", "persons")


# ── FalkorDB Loader ───────────────────────────────────────────────────────────

def _load_falkordb(client: FalkorDBClient, nodes: List[Dict], edges: List[Dict]):
    """Batch-load via FalkorDB Cypher CREATE queries."""
    # Clear existing data
    print(f"  [FalkorDB] Clearing existing data...")
    try:
        client.run_query("MATCH (n) DETACH DELETE n")
    except Exception:
        pass  # Graph may not exist yet

    # Load nodes in batches
    print(f"  [FalkorDB] Loading nodes...")
    for i in range(0, len(nodes), BATCH_SIZE):
        batch = nodes[i:i + BATCH_SIZE]
        params = []
        for n in batch:
            params.append({
                "id": _safe_int(n["id"]),
                "public": _safe_int(n.get("public", "0")),
                "completion_pct": _safe_int(n.get("completion_pct", "0")),
                "gender": _safe_int(n.get("gender", "0")),
                "region": n.get("region", ""),
                "age": _safe_int(n.get("age", "0")),
            })
        # FalkorDB supports UNWIND
        client.run_query(
            "UNWIND $batch AS row "
            "CREATE (n:Person {id: row.id, public: row.public, "
            "completion_pct: row.completion_pct, gender: row.gender, "
            "region: row.region, age: row.age}) "
            "RETURN count(n) AS cnt",
            {"batch": params},
        )
    # Create indexes BEFORE loading edges so node MATCH lookups are indexed
    print(f"  [FalkorDB] Creating indexes...")
    try:
        client.run_query("CREATE INDEX FOR (n:Person) ON (n.id)")
    except Exception as e:
        print(f"    Index warning: {e}")
    try:
        client.run_query("CREATE INDEX FOR (n:Person) ON (n.age)")
    except Exception as e:
        print(f"    Index warning: {e}")
    try:
        client.run_query("CREATE INDEX FOR (n:Person) ON (n.region)")
    except Exception as e:
        print(f"    Index warning: {e}")

    # Load edges in batches
    print(f"  [FalkorDB] Loading edges...")
    for i in range(0, len(edges), BATCH_SIZE):
        batch = edges[i:i + BATCH_SIZE]
        params = [{"src": _safe_int(e["source_id"]), "dst": _safe_int(e["target_id"])} for e in batch]
        client.run_query(
            "UNWIND $batch AS row "
            "MATCH (a:Person {id: row.src}), (b:Person {id: row.dst}) "
            "CREATE (a)-[:FRIEND_OF]->(b) "
            "RETURN count(a) AS cnt",
            {"batch": params},
        )
        if (i // BATCH_SIZE) % 2 == 0 or (i + BATCH_SIZE) >= len(edges):
            print(f"    Edges: {min(i + BATCH_SIZE, len(edges)):,}/{len(edges):,}")
