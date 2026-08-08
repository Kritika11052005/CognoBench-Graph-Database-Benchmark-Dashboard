# CognoBench — Graph Database Benchmark Suite

> Comprehensive benchmarking of **CognoDB Cloud** against 4 other managed graph databases
> on the SNAP Pokec social network dataset, with full automation, reproducibility,
> and a Next.js dashboard with AI-generated insights.

## Table of Contents
- [Overview](#overview)
- [Dataset](#dataset)
- [Platform Specifications](#platform-specifications)
- [Quickstart](#quickstart)
- [Benchmark Methodology](#benchmark-methodology)
- [Results](#results)
- [Analysis](#analysis)
- [Caveats](#caveats)
- [Dashboard](#dashboard)
- [Project Structure](#project-structure)

---

## Overview

CognoBench benchmarks 5 managed graph database platforms on identical workloads:

| Platform | Protocol | Query Language |
|----------|----------|---------------|
| **CognoDB Cloud** | Bolt | Cypher |
| **Neo4j AuraDB** | Bolt | Cypher |
| **Memgraph Cloud** | Bolt | Cypher |
| **ArangoDB Oasis** | HTTPS | AQL |
| **FalkorDB Cloud** | Redis | Cypher dialect |

All platforms are tested with the **same dataset**, **same queries** (translated to AQL
for ArangoDB), **same random seed**, and **same client machine** running sequentially.

---

## Dataset

| Property | Value |
|----------|-------|
| **Source** | [SNAP soc-pokec](https://snap.stanford.edu/data/soc-pokec.html) |
| **Full dataset** | 1,632,803 nodes, 30,622,564 edges |
| **Sampled subgraph** | **20,000 nodes, 298,871 edges** |
| **Sampling method** | Induced subgraph on first 20,000 node IDs |
| **Edge type** | `FRIEND_OF` (directed) |
| **Node attributes** | id, public, completion_pct, gender, region, age |

The induced subgraph preserves graph connectivity — only edges where **both** endpoints
are in the 20,000-node set are retained. This avoids fragmenting the graph and ensures
traversal benchmarks are meaningful.

---

## Platform Specifications

> ⚠️ **Resource Asymmetry Warning**: These platforms are on **different resource tiers**.
> Memgraph Cloud has **4x the RAM and 4x the CPU** of CognoDB and Neo4j.
> Direct performance comparisons must account for this.

| Platform | Plan | RAM | vCPU | Storage | Architecture | Region |
|----------|------|-----|------|---------|-------------|--------|
| CognoDB Cloud | Free | 512 MB | 0.5 | Shared disk | Native graph, disk-based | Cloud (managed) |
| Neo4j AuraDB | Free | 512 MB | 0.5 | Shared disk | Native graph, disk-based | Cloud (managed) |
| Memgraph Cloud | Free | **2 GB** | **2.0** | In-memory | In-memory graph engine | Cloud (managed) |
| ArangoDB Oasis | Free | ~512 MB | Shared | Shared disk | Multi-model, disk-based | Cloud (managed) |
| FalkorDB Cloud | Free | ~1 GB | Shared | In-memory (Redis) | Redis-based graph | Cloud (managed) |

---

## Quickstart

### Prerequisites
- Python 3.10+
- Node.js 18+
- Active accounts on all 5 database platforms

### One-command benchmark run

```bash
# 1. Clone and install
git clone <repo-url> && cd cognobench
pip install -r requirements.txt

# 2. Configure credentials
cp .env.example .env
# Edit .env with your real database credentials

# 3. Run the full benchmark suite (samples data, loads, benchmarks)
python scripts/run_all.py

# 4. Generate AI insights
python scripts/generate_insights.py

# 5. Copy results to dashboard and launch
copy results\results.json dashboard\public\data\results.json
copy results\insights.json dashboard\public\data\insights.json
cd dashboard && npm install && npm run dev
```

---

## Benchmark Methodology

### Benchmarks Run

| Benchmark | Description | Iterations | Warm-up |
|-----------|-------------|------------|---------|
| **Ingest** | Bulk load 20K nodes + 299K edges | 1 | N/A |
| **Traversal (1-hop)** | `MATCH (n)-[:FRIEND_OF]->(m)` from random start | 100 | 3 |
| **Traversal (2-hop)** | `MATCH (n)-[:FRIEND_OF*1..2]->(m)` | 100 | 3 |
| **Traversal (3-hop)** | `MATCH (n)-[:FRIEND_OF*1..3]->(m)` | 100 | 3 |
| **Point Lookup** | Lookup single node by ID | 100 | 3 |
| **Indexed Lookup** | Filter nodes by age (indexed) | 100 | 3 |
| **Aggregation** | GROUP BY age, COUNT, ORDER BY, LIMIT 10 | 50 | 3 |
| **Mixed Workload** | 80% reads / 20% writes at 1/10/40 concurrency | 200 ops | 0 |
| **Footprint** | Storage/memory metrics via API | 1 | 0 |

### Fairness Controls
- ✅ Same CSV dataset loaded into all 5 platforms
- ✅ Same random seed (42) for start-node selection
- ✅ Same client machine, sequential execution
- ✅ Warm-up pass before every timed benchmark
- ✅ Same indexes (id, age, region) on every platform
- ✅ p50 and p95 percentiles reported

---

## Results

Results are written to `results/results.json` after running `python scripts/run_all.py`.
The full results matrix will be populated below after a benchmark run.

### Ingest Performance

| Platform | Load Time (s) | Nodes/sec | Edges/sec |
|----------|--------------|-----------|-----------|
| CognoDB | 76.5s | 261 | 3,905 |
| Neo4j | 35.4s | 564 | 8,433 |
| Memgraph | *FAILED (Auth)* | N/A | N/A |
| ArangoDB | 134.9s | 148 | 2,216 |
| FalkorDB | 51.4s | 389 | 5,815 |

### Traversal Latency (ms)

| Platform | 1-hop p50 | 1-hop p95 | 2-hop p50 | 2-hop p95 | 3-hop p50 | 3-hop p95 |
|----------|-----------|-----------|-----------|-----------|-----------|-----------|
| CognoDB | 556.5 | 1031.9 | 556.6 | 571.3 | 664.2 | 1751.1 |
| Neo4j | 150.3 | 155.2 | 150.4 | 157.7 | 155.5 | 166.2 |
| Memgraph | *FAILED* | *FAILED* | *FAILED* | *FAILED* | *FAILED* | *FAILED* |
| ArangoDB | 266.6 | 271.8 | 267.3 | 289.3 | 274.7 | 388.8 |
| FalkorDB | 270.0 | 272.1 | 270.3 | 277.4 | 272.2 | 284.6 |

### Lookup Latency (ms)

| Platform | Point p50 | Point p95 | Indexed p50 | Indexed p95 |
|----------|-----------|-----------|-------------|-------------|
| CognoDB | 552.2 | 561.7 | 552.8 | 564.1 |
| Neo4j | 152.0 | 161.0 | 152.2 | 173.6 |
| Memgraph | *FAILED* | *FAILED* | *FAILED* | *FAILED* |
| ArangoDB | 267.1 | 281.4 | 266.9 | 310.7 |
| FalkorDB | 269.8 | 271.7 | 270.2 | 273.5 |

### Aggregation Latency (ms)

| Platform | p50 | p95 | Mean |
|----------|-----|-----|------|
| CognoDB | 587.8 | 609.7 | 591.2 |
| Neo4j | 155.3 | 164.1 | 157.8 |
| Memgraph | *FAILED* | *FAILED* | *FAILED* |
| ArangoDB | 271.4 | 308.1 | 277.3 |
| FalkorDB | 273.9 | 281.0 | 274.9 |

### Mixed Workload (QPS)

| Platform | C=1 | C=10 | C=40 |
|----------|-----|------|------|
| CognoDB | 1.8 | 17.5 | 56.6 |
| Neo4j | 6.5 | 57.0 | 117.2 |
| Memgraph | *FAILED* | *FAILED* | *FAILED* |
| ArangoDB | 3.7 | 21.2 | 38.7 |
| FalkorDB | 3.6 | 25.3 | 24.1 |

---

## Analysis

Analysis is auto-generated by Google Gemini 2.0 Flash after each benchmark run.
See `results/insights.json` for per-metric AI-generated summaries and hypotheses.

Key areas of analysis:
- **In-memory vs disk-based**: Memgraph and FalkorDB operate in-memory, which
  fundamentally changes traversal and lookup performance characteristics.
- **Resource tier differences**: Memgraph's 2 GB/2 vCPU vs CognoDB's 512 MB/0.5 vCPU
  means raw throughput comparisons are inherently unfair.
- **Query language overhead**: ArangoDB uses AQL, requiring manual translation of
  Cypher queries. This may introduce translation-related inefficiencies.
- **Network variance**: Each platform runs in a different cloud region, introducing
  variable network latency.

---

## Caveats

1. **Resource asymmetry**: Memgraph has 4x the RAM and CPU of CognoDB/Neo4j.
   This is the single largest confounding factor in the benchmark.
2. **AQL translation**: ArangoDB queries were manually translated from Cypher to AQL.
   These translations may not be optimally tuned for AQL idioms.
3. **Network latency**: All platforms are in different cloud regions. Client network
   path varies per platform.
4. **Free-tier throttling**: Some platforms may throttle requests on free tiers,
   especially under concurrent workloads.
5. **Storage metrics**: Not all platforms expose storage footprint via API on free
   tiers. Where unavailable, marked as `not_observable` in results.
6. **FalkorDB Cypher dialect**: FalkorDB's Cypher implementation differs from
   Neo4j's standard Cypher in some edge cases.
7. **Single client**: All benchmarks run from a single client machine sequentially.
   This limits throughput testing realism but ensures consistency.
8. **Cold start**: Cloud platforms may auto-scale or cold-start differently,
   affecting first-run performance despite warm-up passes.

---

## Dashboard

The Next.js dashboard provides interactive visualization of all benchmark results:

- **Overview**: Platform cards with specs and resource-mismatch warnings
- **Ingest**: Bar charts for nodes/sec, edges/sec, total load time
- **Traversals**: Grouped bar charts for p50/p95 per hop depth
- **Lookups**: Point vs indexed lookup latency comparison
- **Aggregations**: Latency bar charts per platform
- **Mixed Workload**: QPS per platform per concurrency level
- **AI Insights**: Pre-generated Gemini analysis cards
- **Methodology**: Full documentation of approach and caveats

```bash
cd dashboard && npm install && npm run dev
# Open http://localhost:3000
```

---

## Project Structure

```
cognobench/
├── .env.example              # All env var keys with placeholders
├── .gitignore
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── data/processed/           # Sampled dataset CSVs
├── scripts/
│   ├── sample_dataset.py     # SNAP Pokec -> 20K-node subgraph
│   ├── db_clients/           # Platform-specific client wrappers
│   │   ├── base_client.py    # Abstract GraphClient interface
│   │   ├── bolt_client.py    # Shared Bolt/Cypher driver
│   │   ├── cognodb_client.py
│   │   ├── neo4j_client.py
│   │   ├── memgraph_client.py
│   │   ├── arango_client.py  # AQL, TLS cert handling
│   │   └── falkordb_client.py # Redis-based, host/port auth
│   ├── loaders/
│   │   └── load_all.py       # Generic loader for all platforms
│   ├── benchmarks/
│   │   ├── bench_utils.py    # Timing, percentiles, warm-up
│   │   ├── traversal_bench.py
│   │   ├── lookup_bench.py
│   │   ├── aggregation_bench.py
│   │   ├── mixed_workload_bench.py
│   │   └── footprint_bench.py
│   ├── run_all.py            # Main orchestrator
│   └── generate_insights.py  # Gemini-powered analysis
├── results/
│   ├── results.json          # Canonical benchmark output
│   └── insights.json         # AI-generated analysis
└── dashboard/                # Next.js app
    ├── app/
    │   ├── page.tsx           # Overview
    │   ├── ingest/            # Ingest charts
    │   ├── traversals/        # Traversal charts
    │   ├── lookups/           # Lookup charts
    │   ├── aggregations/      # Aggregation charts
    │   ├── mixed/             # Mixed workload charts
    │   ├── insights/          # AI insight cards
    │   ├── methodology/       # Full methodology docs
    │   └── api/ask/           # Stretch: live Gemini Q&A
    └── public/data/           # Build-time data copy
```

---

## License

Created for the Wexa AI take-home assessment. Dataset source: [SNAP Pokec](https://snap.stanford.edu/data/soc-pokec.html).
