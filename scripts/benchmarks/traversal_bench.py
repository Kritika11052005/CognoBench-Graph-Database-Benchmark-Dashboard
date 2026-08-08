"""
traversal_bench.py — 1-hop, 2-hop, and 3-hop traversal benchmarks.

Uses the same random start-node set across all platforms.
"""

from typing import List

from scripts.db_clients.base_client import GraphClient
from scripts.db_clients.arango_client import ArangoClient
from scripts.benchmarks.bench_utils import (
    BenchmarkResult, generate_start_nodes, run_timed_iterations, make_result,
)

# ── Query templates ────────────────────────────────────────────────────────────
CYPHER_TRAVERSAL = {
    1: "MATCH (n:Person {id: $node_id})-[:FRIEND_OF]->(m) RETURN count(m) AS cnt",
    2: "MATCH (n:Person {id: $node_id})-[:FRIEND_OF*1..2]->(m) RETURN count(m) AS cnt",
    3: "MATCH (n:Person {id: $node_id})-[:FRIEND_OF*1..3]->(m) RETURN count(m) AS cnt",
}

AQL_TRAVERSAL = {
    1: "FOR v IN 1..1 OUTBOUND CONCAT('persons/', @node_id) friendships COLLECT WITH COUNT INTO cnt RETURN cnt",
    2: "FOR v IN 1..2 OUTBOUND CONCAT('persons/', @node_id) friendships COLLECT WITH COUNT INTO cnt RETURN cnt",
    3: "FOR v IN 1..3 OUTBOUND CONCAT('persons/', @node_id) friendships OPTIONS {uniqueVertices: 'none'} COLLECT WITH COUNT INTO cnt RETURN cnt",
}


def run_traversal_bench(
    client: GraphClient,
    node_ids: List[int],
    iterations: int = 100,
) -> List[BenchmarkResult]:
    """Run 1/2/3-hop traversal benchmarks on the given platform."""
    results = []
    is_arango = isinstance(client, ArangoClient)
    start_nodes = node_ids[:iterations]

    for hops in [1, 2, 3]:
        metric = f"traversal_{hops}hop"
        print(f"\n  [{client.platform_name}] Running {metric} ({iterations} iterations)...")

        query_template = AQL_TRAVERSAL[hops] if is_arango else CYPHER_TRAVERSAL[hops]
        param_key = "node_id" if not is_arango else "node_id"

        idx = [0]  # mutable counter for closure

        def run_one():
            node_id = start_nodes[idx[0] % len(start_nodes)]
            idx[0] += 1
            if is_arango:
                client.run_read_only(query_template, {"node_id": str(node_id)})
            else:
                client.run_read_only(query_template, {"node_id": node_id})

        stats = run_timed_iterations(run_one, iterations=iterations, warmup=3, label=metric)
        result = make_result(
            client.platform_name, metric, stats,
            metadata={"hops": hops, "query_language": "AQL" if is_arango else "Cypher"},
        )
        results.append(result)
        print(f"    p50={stats['p50_ms']:.1f}ms  p95={stats['p95_ms']:.1f}ms  mean={stats['mean_ms']:.1f}ms")

    return results
