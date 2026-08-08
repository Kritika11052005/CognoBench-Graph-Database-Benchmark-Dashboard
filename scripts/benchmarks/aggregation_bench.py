"""
aggregation_bench.py — COUNT / GROUP BY aggregation benchmark.

Runs a whole-graph aggregation query: group persons by age, count per group.
"""

from typing import List

from scripts.db_clients.base_client import GraphClient
from scripts.db_clients.arango_client import ArangoClient
from scripts.benchmarks.bench_utils import (
    BenchmarkResult, run_timed_iterations, make_result,
)

# ── Query templates ────────────────────────────────────────────────────────────
CYPHER_AGG = (
    "MATCH (n:Person) "
    "RETURN n.age AS age, count(n) AS cnt "
    "ORDER BY cnt DESC LIMIT 10"
)

AQL_AGG = (
    "FOR doc IN persons "
    "COLLECT age = doc.age WITH COUNT INTO cnt "
    "SORT cnt DESC "
    "LIMIT 10 "
    "RETURN {age: age, cnt: cnt}"
)


def run_aggregation_bench(
    client: GraphClient,
    iterations: int = 50,
) -> List[BenchmarkResult]:
    """Run aggregation benchmark (group-by age with count)."""
    is_arango = isinstance(client, ArangoClient)
    metric = "aggregation"
    print(f"\n  [{client.platform_name}] Running {metric} ({iterations} iterations)...")

    query = AQL_AGG if is_arango else CYPHER_AGG

    def run_one():
        client.run_read_only(query)

    stats = run_timed_iterations(run_one, iterations=iterations, warmup=3, label=metric)
    result = make_result(
        client.platform_name, metric, stats,
        metadata={
            "query": "GROUP BY age, COUNT, ORDER BY cnt DESC LIMIT 10",
            "query_language": "AQL" if is_arango else "Cypher",
        },
    )
    print(f"    p50={stats['p50_ms']:.1f}ms  p95={stats['p95_ms']:.1f}ms  mean={stats['mean_ms']:.1f}ms")
    return [result]
