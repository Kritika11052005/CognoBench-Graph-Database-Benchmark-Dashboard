#!/usr/bin/env python3
"""
run_all.py — Main orchestrator for CognoBench.

Single entrypoint that:
  1. Loads env vars
  2. Samples dataset (if not already done)
  3. Connects to all 5 platforms
  4. Runs loaders + all benchmarks per platform
  5. Writes consolidated results/results.json
  6. Prints summary table

Usage:
    python scripts/run_all.py
"""

import csv
import json
import os
import random
import sys
import time
import traceback

# Ensure the project root is on sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from dotenv import load_dotenv
from tabulate import tabulate

from scripts.db_clients.cognodb_client import CognoDBClient
from scripts.db_clients.neo4j_client import Neo4jClient
from scripts.db_clients.memgraph_client import MemgraphClient
from scripts.db_clients.arango_client import ArangoClient
from scripts.db_clients.falkordb_client import FalkorDBClient
from scripts.loaders.load_all import load_platform
from scripts.benchmarks.bench_utils import generate_start_nodes
from scripts.benchmarks.traversal_bench import run_traversal_bench
from scripts.benchmarks.lookup_bench import run_lookup_bench
from scripts.benchmarks.aggregation_bench import run_aggregation_bench
from scripts.benchmarks.mixed_workload_bench import run_mixed_workload_bench
from scripts.benchmarks.footprint_bench import run_footprint_bench

# ── Configuration ──────────────────────────────────────────────────────────────
RANDOM_SEED = 42
ITERATIONS = 100
RESULTS_DIR = os.path.join(PROJECT_ROOT, "results")
RESULTS_FILE = os.path.join(RESULTS_DIR, "results.json")
PUBLIC_DATA_DIR = os.path.join(PROJECT_ROOT, "dashboard", "public", "data")
PUBLIC_RESULTS_FILE = os.path.join(PUBLIC_DATA_DIR, "results.json")
PROCESSED_DIR = os.path.join(PROJECT_ROOT, "data", "processed")


def load_node_ids() -> list:
    """Load node IDs from the processed CSV."""
    nodes_csv = os.path.join(PROCESSED_DIR, "nodes.csv")
    if not os.path.exists(nodes_csv):
        print("ERROR: data/processed/nodes.csv not found. Run sample_dataset.py first.")
        sys.exit(1)
    ids = []
    with open(nodes_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                ids.append(int(row["id"]))
            except (ValueError, KeyError):
                continue
    print(f"  Loaded {len(ids):,} node IDs for benchmarking")
    return ids


def main():
    start_time = time.time()

    # ── Load environment ──────────────────────────────────────────────────────
    env_path = os.path.join(PROJECT_ROOT, ".env")
    load_dotenv(env_path)
    print("=" * 70)
    print("  CognoBench - Graph Database Benchmarking Suite")
    print("=" * 70)

    # ── Ensure dataset is sampled ─────────────────────────────────────────────
    if not os.path.exists(os.path.join(PROCESSED_DIR, "nodes.csv")):
        print("\n[STEP 0] Sampling dataset...")
        from scripts.sample_dataset import sample
        sample()
    else:
        print("\n[STEP 0] Processed dataset already exists, skipping sampling.")

    # ── Load node IDs and generate shared random start nodes ──────────────────
    node_ids = load_node_ids()
    rng = random.Random(RANDOM_SEED)
    start_nodes = generate_start_nodes(node_ids, count=ITERATIONS, rng=rng)
    print(f"  Generated {len(start_nodes)} random start nodes (seed={RANDOM_SEED})")

    # ── Initialize all clients ────────────────────────────────────────────────
    print("\n[STEP 1] Connecting to platforms...")
    clients_config = [
        ("CognoDB", CognoDBClient),
        ("Neo4j", Neo4jClient),
        ("Memgraph", MemgraphClient),
        ("ArangoDB", ArangoClient),
        ("FalkorDB", FalkorDBClient),
    ]

    clients = []
    all_results = {
        "meta": {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "random_seed": RANDOM_SEED,
            "iterations": ITERATIONS,
            "dataset": {
                "source": "SNAP soc-pokec",
                "nodes_csv": "data/processed/nodes.csv",
                "edges_csv": "data/processed/edges.csv",
            },
        },
        "platforms": {},
    }

    for name, ClientClass in clients_config:
        try:
            client = ClientClass()
            client.connect()
            clients.append(client)
        except Exception as e:
            print(f"\n  [FAIL] {name}: Connection FAILED - {e}")
            all_results["platforms"][name] = {
                "status": "failed",
                "error": str(e),
                "benchmarks": {},
            }

    # -- Run benchmarks per platform -------------------------------------------
    for client in clients:
        platform = client.platform_name
        print(f"\n{'='*70}")
        print(f"  BENCHMARKING: {platform}")
        print(f"{'='*70}")

        platform_results = {
            "status": "ok",
            "benchmarks": {},
        }

        # -- INGEST ------------------------------------------------------------
        try:
            print(f"\n[{platform}] Phase: INGEST")
            ingest_result = load_platform(client)
            platform_results["benchmarks"]["ingest"] = ingest_result
        except Exception as e:
            print(f"  [FAIL] {platform} ingest FAILED: {e}")
            traceback.print_exc()
            platform_results["benchmarks"]["ingest"] = {
                "status": "failed", "error": str(e)
            }

        # -- TRAVERSALS --------------------------------------------------------
        try:
            print(f"\n[{platform}] Phase: TRAVERSALS")
            trav_results = run_traversal_bench(client, start_nodes, iterations=ITERATIONS)
            for r in trav_results:
                platform_results["benchmarks"][r.metric] = r.to_dict()
        except Exception as e:
            print(f"  [FAIL] {platform} traversals FAILED: {e}")
            traceback.print_exc()
            platform_results["benchmarks"]["traversals"] = {
                "status": "failed", "error": str(e)
            }

        # -- LOOKUPS -----------------------------------------------------------
        try:
            print(f"\n[{platform}] Phase: LOOKUPS")
            lookup_results = run_lookup_bench(client, start_nodes, iterations=ITERATIONS)
            for r in lookup_results:
                platform_results["benchmarks"][r.metric] = r.to_dict()
        except Exception as e:
            print(f"  [FAIL] {platform} lookups FAILED: {e}")
            traceback.print_exc()
            platform_results["benchmarks"]["lookups"] = {
                "status": "failed", "error": str(e)
            }

        # -- AGGREGATION -------------------------------------------------------
        try:
            print(f"\n[{platform}] Phase: AGGREGATION")
            agg_results = run_aggregation_bench(client, iterations=50)
            for r in agg_results:
                platform_results["benchmarks"][r.metric] = r.to_dict()
        except Exception as e:
            print(f"  [FAIL] {platform} aggregation FAILED: {e}")
            traceback.print_exc()
            platform_results["benchmarks"]["aggregation"] = {
                "status": "failed", "error": str(e)
            }

        # -- MIXED WORKLOAD ----------------------------------------------------
        try:
            print(f"\n[{platform}] Phase: MIXED WORKLOAD")
            mixed_results = run_mixed_workload_bench(client, start_nodes)
            for r in mixed_results:
                platform_results["benchmarks"][r.metric] = r.to_dict()
        except Exception as e:
            print(f"  [FAIL] {platform} mixed workload FAILED: {e}")
            traceback.print_exc()
            platform_results["benchmarks"]["mixed_workload"] = {
                "status": "failed", "error": str(e)
            }

        # -- FOOTPRINT ---------------------------------------------------------
        try:
            print(f"\n[{platform}] Phase: FOOTPRINT")
            fp_results = run_footprint_bench(client)
            for r in fp_results:
                platform_results["benchmarks"][r.metric] = r.to_dict()
        except Exception as e:
            print(f"  [FAIL] {platform} footprint FAILED: {e}")
            traceback.print_exc()
            platform_results["benchmarks"]["footprint"] = {
                "status": "failed", "error": str(e)
            }

        all_results["platforms"][platform] = platform_results

    # ── Close connections ─────────────────────────────────────────────────────
    print(f"\n{'='*70}")
    print("  Closing connections...")
    for client in clients:
        try:
            client.close()
        except Exception:
            pass

    # ── Write results ─────────────────────────────────────────────────────────
    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs(PUBLIC_DATA_DIR, exist_ok=True)
    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, default=str)
    with open(PUBLIC_RESULTS_FILE, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, default=str)
    print(f"\n  Results written to {RESULTS_FILE} and {PUBLIC_RESULTS_FILE}")

    # ── Print summary table ───────────────────────────────────────────────────
    _print_summary(all_results)

    total_time = time.time() - start_time
    print(f"\n  Total benchmark time: {total_time:.0f}s ({total_time/60:.1f}min)")


def _print_summary(results: dict):
    """Print a human-readable summary table to stdout."""
    print(f"\n{'='*70}")
    print("  BENCHMARK SUMMARY")
    print(f"{'='*70}")

    metrics_of_interest = [
        "ingest", "traversal_1hop", "traversal_2hop", "traversal_3hop",
        "lookup_point", "lookup_indexed", "aggregation",
        "mixed_c1", "mixed_c10", "mixed_c40",
    ]

    headers = ["Metric"] + [p for p in results["platforms"]]
    rows = []

    for metric in metrics_of_interest:
        row = [metric]
        for platform, pdata in results["platforms"].items():
            if pdata.get("status") == "failed":
                row.append("FAILED")
                continue
            bench = pdata.get("benchmarks", {}).get(metric, {})
            if not bench or bench.get("status") == "failed":
                row.append("N/A")
            elif metric == "ingest":
                row.append(f"{bench.get('load_time_seconds', 'N/A')}s")
            elif metric.startswith("mixed_"):
                qps = bench.get("metadata", {}).get("qps", "N/A")
                row.append(f"{qps} qps")
            else:
                p50 = bench.get("p50_ms", "N/A")
                p95 = bench.get("p95_ms", "N/A")
                row.append(f"p50={p50}ms p95={p95}ms")
        rows.append(row)

    print(tabulate(rows, headers=headers, tablefmt="grid"))


if __name__ == "__main__":
    main()
