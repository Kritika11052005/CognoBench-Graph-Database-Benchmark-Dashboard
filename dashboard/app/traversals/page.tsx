"use client";

import { useEffect, useState } from "react";
import MetricBarChart from "../components/MetricBarChart";
import { ResultsData, PLATFORM_INFO, BenchmarkEntry } from "../lib/types";

export default function TraversalsPage() {
  const [results, setResults] = useState<ResultsData | null>(null);
  useEffect(() => {
    fetch("/data/results.json").then((r) => r.json()).then(setResults).catch(() => {});
  }, []);

  const hops = [1, 2, 3];

  const chartData = hops.map((hop) => {
    const row: Record<string, unknown> = { hop: `${hop}-hop` };
    if (results) {
      for (const [name, p] of Object.entries(results.platforms)) {
        if (p.status === "failed") continue;
        const bench = p.benchmarks?.[`traversal_${hop}hop`] as BenchmarkEntry | undefined;
        if (bench && bench.p50_ms !== undefined) {
          row[`${name}_p50`] = bench.p50_ms;
          row[`${name}_p95`] = bench.p95_ms;
        }
      }
    }
    return row;
  });

  const platformNames = results
    ? Object.keys(results.platforms).filter((n) => results.platforms[n].status !== "failed")
    : [];

  const p50Bars = platformNames.map((name) => ({
    dataKey: `${name}_p50`,
    name: `${name} p50`,
    color: PLATFORM_INFO[name]?.color || "#888",
  }));

  const p95Bars = platformNames.map((name) => ({
    dataKey: `${name}_p95`,
    name: `${name} p95`,
    color: (PLATFORM_INFO[name]?.color || "#888") + "99",
  }));

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-100">Traversal Benchmarks</h1>
        <p className="text-gray-400 mt-1">
          1-hop, 2-hop, and 3-hop graph traversals from 100 random start nodes.
        </p>
      </div>

      <MetricBarChart
        title="Traversal Latency - p50 (ms)"
        data={chartData}
        bars={p50Bars}
        xKey="hop"
        yLabel="ms (p50)"
        height={400}
      />

      <MetricBarChart
        title="Traversal Latency - p95 (ms)"
        data={chartData}
        bars={p95Bars}
        xKey="hop"
        yLabel="ms (p95)"
        height={400}
      />

      {/* Details table */}
      <div className="glass-card p-6">
        <h3 className="text-lg font-semibold text-gray-200 mb-4">Detailed Results</h3>
        <div className="overflow-x-auto">
          <table className="data-table">
            <thead>
              <tr>
                <th>Platform</th>
                <th>Metric</th>
                <th>p50 (ms)</th>
                <th>p95 (ms)</th>
                <th>Mean (ms)</th>
                <th>Iterations</th>
              </tr>
            </thead>
            <tbody>
              {results &&
                Object.entries(results.platforms)
                  .filter(([, p]) => p.status !== "failed")
                  .flatMap(([name, p]) =>
                    hops.map((hop) => {
                      const bench = p.benchmarks?.[`traversal_${hop}hop`] as BenchmarkEntry | undefined;
                      return (
                        <tr key={`${name}-${hop}`}>
                          <td style={{ color: PLATFORM_INFO[name]?.color }}>{name}</td>
                          <td>{hop}-hop</td>
                          <td className="font-mono">{bench?.p50_ms?.toFixed(1) || "N/A"}</td>
                          <td className="font-mono">{bench?.p95_ms?.toFixed(1) || "N/A"}</td>
                          <td className="font-mono">{bench?.mean_ms?.toFixed(1) || "N/A"}</td>
                          <td className="font-mono">{bench?.iterations || "N/A"}</td>
                        </tr>
                      );
                    })
                  )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
