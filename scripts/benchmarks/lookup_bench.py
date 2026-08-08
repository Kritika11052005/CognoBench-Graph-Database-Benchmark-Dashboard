"""
lookup_bench.py — Point lookup by ID and indexed lookup by attribute.

Measures latency of single-node retrieval with and without attribute filtering.
"""

import random
from typing import List

from scripts.db_clients.base_client import GraphClient
from scripts.db_clients.arango_client import ArangoClient
from scripts.benchmarks.bench_utils import (
    BenchmarkResult, run_timed_iterations, make_result,
)

# ── Query templates ────────────────────────────────────────────────────────────
CYPHER_POINT_LOOKUP = "MATCH (n:Person {id: $node_id}) RETURN n.id, n.age, n.region"
AQL_POINT_LOOKUP = "FOR doc IN persons FILTER doc.id == @node_id RETURN {id: doc.id, age: doc.age, region: doc.region}"

CYPHER_INDEX_LOOKUP = "MATCH (n:Person) WHERE n.age = $age RETURN n.id, n.age LIMIT 10"
AQL_INDEX_LOOKUP = "FOR doc IN persons FILTER doc.age == @age LIMIT 10 RETURN {id: doc.id, age: doc.age}"


def run_lookup_bench(
    client: GraphClient,
    node_ids: List[int],
    iterations: int = 100,
) -> List[BenchmarkResult]:
    """Run point-lookup and indexed-lookup benchmarks."""
    results = []
    is_arango = isinstance(client, ArangoClient)
    rng = random.Random(42)

    # ── Point Lookup by ID ────────────────────────────────────────────────────
    metric = "lookup_point"
    print(f"\n  [{client.platform_name}] Running {metric} ({iterations} iterations)...")

    query = AQL_POINT_LOOKUP if is_arango else CYPHER_POINT_LOOKUP
    start_nodes = [rng.choice(node_ids) for _ in range(iterations)]
    idx = [0]

    def run_point():
        nid = start_nodes[idx[0] % len(start_nodes)]
        idx[0] += 1
        if is_arango:
            client.run_read_only(query, {"node_id": nid})
        else:
            client.run_read_only(query, {"node_id": nid})

    stats = run_timed_iterations(run_point, iterations=iterations, warmup=3, label=metric)
    results.append(make_result(
        client.platform_name, metric, stats,
        metadata={"index_property": "id", "query_language": "AQL" if is_arango else "Cypher"},
    ))
    print(f"    p50={stats['p50_ms']:.1f}ms  p95={stats['p95_ms']:.1f}ms  mean={stats['mean_ms']:.1f}ms")

    # ── Indexed Lookup by Age ─────────────────────────────────────────────────
    metric = "lookup_indexed"
    print(f"\n  [{client.platform_name}] Running {metric} ({iterations} iterations)...")

    query = AQL_INDEX_LOOKUP if is_arango else CYPHER_INDEX_LOOKUP
    ages = [rng.randint(15, 50) for _ in range(iterations)]
    idx = [0]

    def run_indexed():
        age = ages[idx[0] % len(ages)]
        idx[0] += 1
        client.run_read_only(query, {"age": age})

    stats = run_timed_iterations(run_indexed, iterations=iterations, warmup=3, label=metric)
    results.append(make_result(
        client.platform_name, metric, stats,
        metadata={"index_property": "age", "query_language": "AQL" if is_arango else "Cypher"},
    ))
    print(f"    p50={stats['p50_ms']:.1f}ms  p95={stats['p95_ms']:.1f}ms  mean={stats['mean_ms']:.1f}ms")

    return results
