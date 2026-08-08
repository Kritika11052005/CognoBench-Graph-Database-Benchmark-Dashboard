"""
mixed_workload_bench.py — Concurrent read/write throughput benchmark.

Uses ThreadPoolExecutor to simulate mixed workloads (80% reads, 20% writes).
Sweeps concurrency levels 1 / 10 / 40.
"""

import random
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Any

from scripts.db_clients.base_client import GraphClient
from scripts.db_clients.arango_client import ArangoClient
from scripts.benchmarks.bench_utils import BenchmarkResult

# ── Query templates ────────────────────────────────────────────────────────────
CYPHER_READ = "MATCH (n:Person {id: $node_id})-[:FRIEND_OF]->(m) RETURN count(m) AS cnt"
AQL_READ = "FOR v IN 1..1 OUTBOUND CONCAT('persons/', @node_id) friendships COLLECT WITH COUNT INTO cnt RETURN cnt"

CYPHER_WRITE = (
    "CREATE (t:TempNode {id: $temp_id, ts: $ts}) "
    "WITH t MATCH (p:Person {id: $node_id}) "
    "CREATE (p)-[:TEMP_EDGE]->(t) "
    "RETURN t.id"
)
AQL_WRITE = (
    "LET t = (INSERT {_key: TO_STRING(@temp_id), id: @temp_id, ts: @ts} INTO persons RETURN NEW) "
    "RETURN t"
)

CYPHER_CLEANUP = "MATCH (t:TempNode) DETACH DELETE t"
AQL_CLEANUP = "FOR doc IN persons FILTER doc.ts != null REMOVE doc IN persons"

CONCURRENCY_LEVELS = [1, 10, 40]
OPS_PER_LEVEL = 200  # total operations per concurrency level
READ_RATIO = 0.8


def run_mixed_workload_bench(
    client: GraphClient,
    node_ids: List[int],
) -> List[BenchmarkResult]:
    """Run concurrent read/write throughput test at multiple concurrency levels."""
    results = []
    is_arango = isinstance(client, ArangoClient)
    rng = random.Random(42)

    for concurrency in CONCURRENCY_LEVELS:
        metric = f"mixed_c{concurrency}"
        print(f"\n  [{client.platform_name}] Running {metric} ({OPS_PER_LEVEL} ops, {concurrency} threads)...")

        # Pre-generate operations
        ops = []
        for i in range(OPS_PER_LEVEL):
            if rng.random() < READ_RATIO:
                ops.append(("read", rng.choice(node_ids)))
            else:
                ops.append(("write", rng.choice(node_ids)))

        completed = 0
        errors = 0
        start_time = time.perf_counter()

        def execute_op(op_type: str, target_id: int, op_idx: int):
            nonlocal errors
            try:
                if op_type == "read":
                    q = AQL_READ if is_arango else CYPHER_READ
                    if is_arango:
                        client.run_read_only(q, {"node_id": str(target_id)})
                    else:
                        client.run_read_only(q, {"node_id": target_id})
                else:
                    # Write: create a temp node linked to target
                    temp_id = 9_000_000 + op_idx
                    if is_arango:
                        client.run_query(AQL_WRITE, {
                            "temp_id": temp_id,
                            "ts": time.time(),
                            "node_id": str(target_id),
                        })
                    else:
                        client.run_query(CYPHER_WRITE, {
                            "temp_id": temp_id,
                            "ts": time.time(),
                            "node_id": target_id,
                        })
                return True
            except Exception as e:
                return False

        # Execute with ThreadPoolExecutor
        successes = 0
        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            futures = [
                executor.submit(execute_op, op[0], op[1], i)
                for i, op in enumerate(ops)
            ]
            for future in as_completed(futures):
                if future.result():
                    successes += 1
                else:
                    errors += 1

        elapsed = time.perf_counter() - start_time
        qps = OPS_PER_LEVEL / elapsed if elapsed > 0 else 0

        # Cleanup temp nodes
        try:
            cleanup_q = AQL_CLEANUP if is_arango else CYPHER_CLEANUP
            client.run_query(cleanup_q)
        except Exception:
            pass

        result = BenchmarkResult(
            platform=client.platform_name,
            metric=metric,
            mean_ms=round(elapsed * 1000 / OPS_PER_LEVEL, 3),
            iterations=OPS_PER_LEVEL,
            total_seconds=round(elapsed, 3),
            status="ok" if errors == 0 else "partial",
            error=f"{errors} errors" if errors > 0 else None,
            metadata={
                "concurrency": concurrency,
                "total_ops": OPS_PER_LEVEL,
                "read_ratio": READ_RATIO,
                "write_ratio": 1 - READ_RATIO,
                "qps": round(qps, 1),
                "successes": successes,
                "errors": errors,
            },
        )
        results.append(result)
        print(f"    QPS={qps:.1f}  elapsed={elapsed:.1f}s  errors={errors}")

    return results
