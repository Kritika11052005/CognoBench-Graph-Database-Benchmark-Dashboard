/**
 * Data loading utilities for the CognoBench dashboard.
 * Reads pre-generated JSON from the public directory.
 */

import { ResultsData, InsightsData } from "./types";

let cachedResults: ResultsData | null = null;
let cachedInsights: InsightsData | null = null;

export async function loadResults(): Promise<ResultsData> {
  if (cachedResults) return cachedResults;
  try {
    const res = await fetch("/data/results.json");
    cachedResults = await res.json();
    return cachedResults!;
  } catch {
    // Return a fallback structure if data isn't available yet
    return getFallbackResults();
  }
}

export async function loadInsights(): Promise<InsightsData> {
  if (cachedInsights) return cachedInsights;
  try {
    const res = await fetch("/data/insights.json");
    cachedInsights = await res.json();
    return cachedInsights!;
  } catch {
    return getFallbackInsights();
  }
}

function getFallbackResults(): ResultsData {
  return {
    meta: {
      timestamp: new Date().toISOString(),
      random_seed: 42,
      iterations: 100,
      dataset: {
        source: "SNAP soc-pokec",
        nodes_csv: "data/processed/nodes.csv",
        edges_csv: "data/processed/edges.csv",
      },
    },
    platforms: {
      CognoDB: {
        status: "pending",
        benchmarks: {
          ingest: { platform: "CognoDB", nodes_loaded: 0, edges_loaded: 0, load_time_seconds: 0, nodes_per_sec: 0, edges_per_sec: 0 },
        },
      },
      Neo4j: { status: "pending", benchmarks: {} },
      Memgraph: { status: "pending", benchmarks: {} },
      ArangoDB: { status: "pending", benchmarks: {} },
      FalkorDB: { status: "pending", benchmarks: {} },
    },
  };
}

function getFallbackInsights(): InsightsData {
  const fallback = {
    summary: "Benchmark results not yet available. Run the benchmark suite first.",
    hypothesis: "Run `python scripts/run_all.py` followed by `python scripts/generate_insights.py` to generate data.",
  };
  return {
    ingest: fallback,
    traversal_1hop: fallback,
    traversal_2hop: fallback,
    traversal_3hop: fallback,
    lookup_point: fallback,
    lookup_indexed: fallback,
    aggregation: fallback,
    mixed_workload: fallback,
    footprint: fallback,
    overall: fallback,
  };
}
