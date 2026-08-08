"use client";

import { useEffect, useState } from "react";
import MetricBarChart from "../components/MetricBarChart";
import { ResultsData, PLATFORM_INFO, BenchmarkEntry } from "../lib/types";

export default function MixedPage() {
  const [results, setResults] = useState<ResultsData | null>(null);
  useEffect(() => {
    fetch("/data/results.json").then((r) => r.json()).then(setResults).catch(() => {});
  }, []);

  const concurrencyLevels = [1, 10, 40];

  const chartData = concurrencyLevels.map((c) => {
    const row: Record<string, unknown> = { concurrency: `${c} threads` };
    if (results) {
      for (const [name, p] of Object.entries(results.platforms)) {
        if (p.status === "failed") continue;
        const bench = p.benchmarks?.[`mixed_c${c}`] as BenchmarkEntry | undefined;
        if (bench?.metadata?.qps !== undefined) {
          row[name] = bench.metadata.qps;
        }
      }
    }
    return row;
  });

  const platformNames = results
    ? Object.keys(results.platforms).filter((n) => results.platforms[n].status !== "failed")
    : [];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-100">Mixed Workload</h1>
        <p className="text-gray-400 mt-1">
          Concurrent read/write throughput (80% reads, 20% writes) at 1, 10, and 40 threads.
        </p>
      </div>

      <MetricBarChart
        title="Throughput by Concurrency Level (QPS)"
        data={chartData}
        bars={platformNames.map((name) => ({
          dataKey: name,
          name: PLATFORM_INFO[name]?.name || name,
          color: PLATFORM_INFO[name]?.color || "#888",
        }))}
        xKey="concurrency"
        yLabel="queries/sec"
        height={450}
      />

      <div className="glass-card p-6">
        <h3 className="text-lg font-semibold text-gray-200 mb-4">Detailed Results</h3>
        <div className="overflow-x-auto">
          <table className="data-table">
            <thead>
              <tr>
                <th>Platform</th>
                <th>Concurrency</th>
                <th>QPS</th>
                <th>Avg Latency (ms)</th>
                <th>Errors</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {results &&
                Object.entries(results.platforms)
                  .filter(([, p]) => p.status !== "failed")
                  .flatMap(([name, p]) =>
                    concurrencyLevels.map((c) => {
                      const bench = p.benchmarks?.[`mixed_c${c}`] as BenchmarkEntry | undefined;
                      return (
                        <tr key={`${name}-c${c}`}>
                          <td style={{ color: PLATFORM_INFO[name]?.color }}>{name}</td>
                          <td className="font-mono">{c}</td>
                          <td className="font-mono font-semibold">
                            {(bench?.metadata?.qps as number)?.toFixed(1) || "N/A"}
                          </td>
                          <td className="font-mono">{bench?.mean_ms?.toFixed(1) || "N/A"}</td>
                          <td className="font-mono">
                            {(bench?.metadata?.errors as number) || 0}
                          </td>
                          <td>
                            <span className={`metric-badge ${
                              bench?.status === "ok"
                                ? "bg-green-500/10 text-green-400 border border-green-500/20"
                                : "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                            }`}>
                              {bench?.status || "N/A"}
                            </span>
                          </td>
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
