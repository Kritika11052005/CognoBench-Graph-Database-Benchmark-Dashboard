"""
bench_utils.py — Shared utilities for all benchmark scripts.

Provides timing, percentile computation, warm-up, and random node selection.
"""

import time
import random
from dataclasses import dataclass, field, asdict
from typing import Any, Callable, Dict, List, Optional

import numpy as np


@dataclass
class BenchmarkResult:
    """Result of a single benchmark measurement."""
    platform: str
    metric: str
    p50_ms: float = 0.0
    p95_ms: float = 0.0
    mean_ms: float = 0.0
    min_ms: float = 0.0
    max_ms: float = 0.0
    iterations: int = 0
    total_seconds: float = 0.0
    status: str = "ok"
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return asdict(self)


def generate_start_nodes(node_ids: List[int], count: int = 100,
                         rng: Optional[random.Random] = None) -> List[int]:
    """Pick `count` random node IDs from the available pool, using a seeded RNG."""
    if rng is None:
        rng = random.Random(42)
    return [rng.choice(node_ids) for _ in range(count)]


def run_timed_iterations(
    fn: Callable[[], Any],
    iterations: int = 100,
    warmup: int = 3,
    label: str = "",
) -> Dict[str, Any]:
    """
    Run `fn` for `iterations` timed calls, preceded by `warmup` un-timed calls.
    Returns timing stats in milliseconds.
    """
    # Warm-up (excluded from measurement)
    for _ in range(warmup):
        try:
            fn()
        except Exception:
            pass

    # Timed runs
    latencies_ms = []
    errors = 0
    for i in range(iterations):
        t0 = time.perf_counter()
        try:
            fn()
            elapsed = (time.perf_counter() - t0) * 1000  # ms
            latencies_ms.append(elapsed)
        except Exception as e:
            elapsed = (time.perf_counter() - t0) * 1000
            latencies_ms.append(elapsed)
            errors += 1
            if errors == 1:
                print(f"    [WARN] {label} error: {e}")

    arr = np.array(latencies_ms)
    return {
        "p50_ms": round(float(np.percentile(arr, 50)), 3),
        "p95_ms": round(float(np.percentile(arr, 95)), 3),
        "mean_ms": round(float(np.mean(arr)), 3),
        "min_ms": round(float(np.min(arr)), 3),
        "max_ms": round(float(np.max(arr)), 3),
        "iterations": iterations,
        "errors": errors,
        "total_seconds": round(float(np.sum(arr)) / 1000, 3),
    }


def make_result(platform: str, metric: str, stats: Dict,
                metadata: Optional[Dict] = None) -> BenchmarkResult:
    """Create a BenchmarkResult from timing stats."""
    return BenchmarkResult(
        platform=platform,
        metric=metric,
        p50_ms=stats["p50_ms"],
        p95_ms=stats["p95_ms"],
        mean_ms=stats["mean_ms"],
        min_ms=stats["min_ms"],
        max_ms=stats["max_ms"],
        iterations=stats["iterations"],
        total_seconds=stats["total_seconds"],
        status="ok" if stats["errors"] == 0 else "partial",
        error=f"{stats['errors']} errors" if stats["errors"] > 0 else None,
        metadata=metadata or {},
    )
