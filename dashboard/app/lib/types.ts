/**
 * Type definitions for CognoBench dashboard data.
 */

export interface BenchmarkMeta {
  timestamp: string;
  random_seed: number;
  iterations: number;
  dataset: {
    source: string;
    nodes_csv: string;
    edges_csv: string;
  };
}

export interface IngestResult {
  platform: string;
  nodes_loaded: number;
  edges_loaded: number;
  load_time_seconds: number;
  nodes_per_sec: number;
  edges_per_sec: number;
}

export interface BenchmarkEntry {
  platform: string;
  metric: string;
  p50_ms: number;
  p95_ms: number;
  mean_ms: number;
  min_ms: number;
  max_ms: number;
  iterations: number;
  total_seconds: number;
  status: string;
  error?: string | null;
  metadata: Record<string, unknown>;
}

export interface PlatformResults {
  status: string;
  error?: string;
  benchmarks: Record<string, IngestResult | BenchmarkEntry | { status: string; error: string }>;
}

export interface ResultsData {
  meta: BenchmarkMeta;
  platforms: Record<string, PlatformResults>;
}

export interface InsightEntry {
  summary: string;
  hypothesis: string;
}

export type InsightsData = Record<string, InsightEntry>;

// Platform display metadata
export interface PlatformInfo {
  name: string;
  color: string;
  spec: string;
  region: string;
  architecture: string;
}

export const PLATFORM_INFO: Record<string, PlatformInfo> = {
  CognoDB: {
    name: "CognoDB Cloud",
    color: "#3b82f6",
    spec: "512 MB RAM, 0.5 vCPU",
    region: "Cloud (managed)",
    architecture: "Disk-based, native graph",
  },
  Neo4j: {
    name: "Neo4j AuraDB",
    color: "#8b5cf6",
    spec: "512 MB RAM, 0.5 vCPU",
    region: "Cloud (managed)",
    architecture: "Disk-based, native graph",
  },
  Memgraph: {
    name: "Memgraph Cloud",
    color: "#06b6d4",
    spec: "2 GB RAM, 2 vCPU",
    region: "Cloud (managed)",
    architecture: "In-memory graph engine",
  },
  ArangoDB: {
    name: "ArangoDB Oasis",
    color: "#10b981",
    spec: "~512 MB RAM, shared",
    region: "Cloud (managed)",
    architecture: "Multi-model, disk-based, AQL",
  },
  FalkorDB: {
    name: "FalkorDB Cloud",
    color: "#f59e0b",
    spec: "~1 GB RAM, Redis-based",
    region: "Cloud (managed)",
    architecture: "In-memory, Redis graph",
  },
};

export const PLATFORM_COLORS = Object.values(PLATFORM_INFO).map((p) => p.color);
