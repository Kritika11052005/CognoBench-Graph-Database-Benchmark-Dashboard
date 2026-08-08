#!/usr/bin/env python3
"""
sample_dataset.py — Sample the SNAP Pokec social network into a benchmark-ready subgraph.

Takes the first N node IDs and keeps only edges where BOTH endpoints are in that set
(induced subgraph), targeting 150k–300k edges. Also extracts selected profile attributes.

Outputs:
    data/processed/nodes.csv  — id, public, completion_pct, gender, region, age
    data/processed/edges.csv  — source_id, target_id, rel_type
"""

import csv
import os
import sys
import time

# ── Configuration ──────────────────────────────────────────────────────────────
# Target: ~50k nodes → induced subgraph should yield ~200k–250k edges given
# Pokec's ~19 avg degree. Adjust if needed.
MAX_NODE_ID = 20_000

DATASET_DIR = os.path.join(os.path.dirname(__file__), "..", "dataset")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")

RELATIONSHIPS_FILE = os.path.join(DATASET_DIR, "soc-pokec-relationships.txt")
PROFILES_FILE = os.path.join(DATASET_DIR, "soc-pokec-profiles.txt")

# Profile columns we extract (0-indexed positions in the tab-separated file)
# Columns: user_id(0), public(1), completion_percentage(2), gender(3), region(4),
#           last_login(5), registration(6), AGE(7), ...
PROFILE_COLUMNS = {
    0: "id",
    1: "public",
    2: "completion_pct",
    3: "gender",
    4: "region",
    7: "age",
}


def sample():
    start = time.time()

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # ── Step 1: Determine valid node set ───────────────────────────────────────
    # We use IDs 1..MAX_NODE_ID (Pokec IDs are 1-indexed)
    node_set = set(range(1, MAX_NODE_ID + 1))
    print(f"[1/3] Target node pool: IDs 1..{MAX_NODE_ID:,} ({len(node_set):,} nodes)")

    # ── Step 2: Filter edges (induced subgraph) ───────────────────────────────
    print(f"[2/3] Filtering edges from {RELATIONSHIPS_FILE} ...")
    if not os.path.isfile(RELATIONSHIPS_FILE):
        print(f"  ERROR: relationships file not found at {RELATIONSHIPS_FILE}")
        sys.exit(1)

    edges = []
    nodes_with_edges = set()
    total_scanned = 0

    with open(RELATIONSHIPS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            total_scanned += 1
            parts = line.strip().split("\t")
            if len(parts) < 2:
                continue
            try:
                src, dst = int(parts[0]), int(parts[1])
            except ValueError:
                continue

            # Keep edge only if BOTH endpoints are in our node set
            if src in node_set and dst in node_set:
                edges.append((src, dst))
                nodes_with_edges.add(src)
                nodes_with_edges.add(dst)

            # Optimization: once we've scanned far enough past MAX_NODE_ID
            # source nodes, we can stop (relationships file is roughly ordered)
            # But to be safe, we scan the whole file.

    print(f"  Scanned {total_scanned:,} total edges")
    print(f"  Kept {len(edges):,} edges in induced subgraph")
    print(f"  Nodes with >=1 edge: {len(nodes_with_edges):,}")

    # Write edges.csv
    edges_path = os.path.join(OUTPUT_DIR, "edges.csv")
    with open(edges_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["source_id", "target_id", "rel_type"])
        for src, dst in edges:
            writer.writerow([src, dst, "FRIEND_OF"])
    print(f"  Written -> {edges_path}")

    # ── Step 3: Extract profiles for nodes that have edges ─────────────────────
    print(f"[3/3] Extracting profiles from {PROFILES_FILE} ...")
    if not os.path.isfile(PROFILES_FILE):
        print(f"  WARNING: profiles file not found - writing nodes with IDs only")
        nodes_path = os.path.join(OUTPUT_DIR, "nodes.csv")
        with open(nodes_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "public", "completion_pct", "gender", "region", "age"])
            for nid in sorted(nodes_with_edges):
                writer.writerow([nid, "", "", "", "", ""])
        print(f"  Written -> {nodes_path}")
    else:
        nodes_data = {}
        with open(PROFILES_FILE, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) < 8:
                    continue
                try:
                    uid = int(parts[0])
                except ValueError:
                    continue
                if uid in nodes_with_edges:
                    row = {}
                    for col_idx, col_name in PROFILE_COLUMNS.items():
                        val = parts[col_idx] if col_idx < len(parts) else ""
                        if val == "null":
                            val = ""
                        row[col_name] = val
                    nodes_data[uid] = row

        nodes_path = os.path.join(OUTPUT_DIR, "nodes.csv")
        header = ["id", "public", "completion_pct", "gender", "region", "age"]
        with open(nodes_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            for nid in sorted(nodes_with_edges):
                if nid in nodes_data:
                    row = nodes_data[nid]
                    writer.writerow([row.get(h, "") for h in header])
                else:
                    writer.writerow([nid, "", "", "", "", ""])

        print(f"  Extracted profiles for {len(nodes_data):,} nodes")
        print(f"  Written -> {nodes_path}")

    elapsed = time.time() - start

    # ── Summary ────────────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("  DATASET SAMPLING COMPLETE")
    print("=" * 60)
    print(f"  Nodes:  {len(nodes_with_edges):,}")
    print(f"  Edges:  {len(edges):,}")
    print(f"  Time:   {elapsed:.1f}s")
    print(f"  Output: {OUTPUT_DIR}")
    print("=" * 60)

    return len(nodes_with_edges), len(edges)


if __name__ == "__main__":
    sample()
