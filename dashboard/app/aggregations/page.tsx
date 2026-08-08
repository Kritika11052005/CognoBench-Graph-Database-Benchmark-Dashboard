"use client";

import { useEffect, useState } from "react";
import MetricBarChart from "../components/MetricBarChart";
import { ResultsData, PLATFORM_INFO, BenchmarkEntry } from "../lib/types";

export default function AggregationsPage() {
  const [results, setResults] = useState<ResultsData | null>(null);
  useEffect(() => {
    fetch("/data/results.json").then((r) => r.json()).then(setResults).catch(() => {});
  }, []);

  const chartData = results
    ? Object.entries(results.platforms)
        .filter(([, p]) => p.status !== "failed" && p.benchmarks?.aggregation)
        .map(([name, p]) => {
          const bench = p.benchmarks.aggregation as BenchmarkEntry;
          return {
            platform: name,
            p50: bench.p50_ms || 0,
            p95: bench.p95_ms || 0,
            mean: bench.mean_ms || 0,
          };
        })
    : [];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-100">Aggregation Benchmarks</h1>
        <p className="text-gray-400 mt-1">
          GROUP BY age with COUNT across all persons, ordered by count descending.
        </p>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <MetricBarChart
          title="Aggregation Latency - p50 (ms)"
          data={chartData}
          bars={[{ dataKey: "p50", name: "p50 (ms)", color: "#10b981" }]}
          yLabel="ms"
        />
        <MetricBarChart
          title="Aggregation Latency - p95 (ms)"
          data={chartData}
          bars={[{ dataKey: "p95", name: "p95 (ms)", color: "#f59e0b" }]}
          yLabel="ms"
        />
      </div>

      <div className="glass-card p-6">
        <h3 className="text-lg font-semibold text-gray-200 mb-4">Query Details</h3>
        <div className="p-4 rounded-lg bg-gray-900/50 border border-gray-700/50 mb-4">
          <p className="text-xs text-gray-500 uppercase mb-2">Cypher</p>
          <code className="text-sm text-green-400 font-mono">
            MATCH (n:Person) RETURN n.age AS age, count(n) AS cnt ORDER BY cnt DESC LIMIT 10
          </code>
        </div>
        <div className="p-4 rounded-lg bg-gray-900/50 border border-gray-700/50">
          <p className="text-xs text-gray-500 uppercase mb-2">AQL (ArangoDB)</p>
          <code className="text-sm text-emerald-400 font-mono">
            FOR doc IN persons COLLECT age = doc.age WITH COUNT INTO cnt SORT cnt DESC LIMIT 10 RETURN &#123;age, cnt&#125;
          </code>
        </div>
      </div>

      <div className="glass-card p-6">
        <h3 className="text-lg font-semibold text-gray-200 mb-4">Results</h3>
        <div className="overflow-x-auto">
          <table className="data-table">
            <thead>
              <tr>
                <th>Platform</th>
                <th>p50 (ms)</th>
                <th>p95 (ms)</th>
                <th>Mean (ms)</th>
                <th>Language</th>
              </tr>
            </thead>
            <tbody>
              {chartData.map((row) => (
                <tr key={row.platform}>
                  <td style={{ color: PLATFORM_INFO[row.platform]?.color }}>
                    {PLATFORM_INFO[row.platform]?.name || row.platform}
                  </td>
                  <td className="font-mono">{row.p50.toFixed(1)}</td>
                  <td className="font-mono">{row.p95.toFixed(1)}</td>
                  <td className="font-mono">{row.mean.toFixed(1)}</td>
                  <td className="text-gray-400 text-xs">
                    {row.platform === "ArangoDB" ? "AQL" : "Cypher"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
