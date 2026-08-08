"use client";

import { useEffect, useState } from "react";
import MetricBarChart from "../components/MetricBarChart";
import { ResultsData, PLATFORM_INFO, BenchmarkEntry } from "../lib/types";

export default function LookupsPage() {
  const [results, setResults] = useState<ResultsData | null>(null);
  useEffect(() => {
    fetch("/data/results.json").then((r) => r.json()).then(setResults).catch(() => {});
  }, []);

  const lookupTypes = ["lookup_point", "lookup_indexed"];
  const labels: Record<string, string> = {
    lookup_point: "Point Lookup (by ID)",
    lookup_indexed: "Indexed Lookup (by Age)",
  };

  const chartData = lookupTypes.map((type) => {
    const row: Record<string, unknown> = { lookup: labels[type] };
    if (results) {
      for (const [name, p] of Object.entries(results.platforms)) {
        if (p.status === "failed") continue;
        const bench = p.benchmarks?.[type] as BenchmarkEntry | undefined;
        if (bench?.p50_ms !== undefined) {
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

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-100">Lookup Benchmarks</h1>
        <p className="text-gray-400 mt-1">
          Point lookup by node ID and indexed attribute lookup by age.
        </p>
      </div>

      <MetricBarChart
        title="Lookup Latency - p50 (ms)"
        data={chartData}
        bars={platformNames.map((name) => ({
          dataKey: `${name}_p50`,
          name: `${name} p50`,
          color: PLATFORM_INFO[name]?.color || "#888",
        }))}
        xKey="lookup"
        yLabel="ms (p50)"
      />

      <MetricBarChart
        title="Lookup Latency - p95 (ms)"
        data={chartData}
        bars={platformNames.map((name) => ({
          dataKey: `${name}_p95`,
          name: `${name} p95`,
          color: (PLATFORM_INFO[name]?.color || "#888") + "99",
        }))}
        xKey="lookup"
        yLabel="ms (p95)"
      />

      {/* Table */}
      <div className="glass-card p-6">
        <h3 className="text-lg font-semibold text-gray-200 mb-4">Detailed Results</h3>
        <div className="overflow-x-auto">
          <table className="data-table">
            <thead>
              <tr>
                <th>Platform</th>
                <th>Type</th>
                <th>p50 (ms)</th>
                <th>p95 (ms)</th>
                <th>Mean (ms)</th>
                <th>Index Property</th>
              </tr>
            </thead>
            <tbody>
              {results &&
                Object.entries(results.platforms)
                  .filter(([, p]) => p.status !== "failed")
                  .flatMap(([name, p]) =>
                    lookupTypes.map((type) => {
                      const bench = p.benchmarks?.[type] as BenchmarkEntry | undefined;
                      return (
                        <tr key={`${name}-${type}`}>
                          <td style={{ color: PLATFORM_INFO[name]?.color }}>{name}</td>
                          <td>{labels[type]}</td>
                          <td className="font-mono">{bench?.p50_ms?.toFixed(1) || "N/A"}</td>
                          <td className="font-mono">{bench?.p95_ms?.toFixed(1) || "N/A"}</td>
                          <td className="font-mono">{bench?.mean_ms?.toFixed(1) || "N/A"}</td>
                          <td className="text-gray-400 text-xs">
                            {(bench?.metadata?.index_property as string) || "N/A"}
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
