"use client";

import { useEffect, useState } from "react";
import MetricBarChart from "../components/MetricBarChart";
import { ResultsData, PLATFORM_INFO, IngestResult } from "../lib/types";

export default function IngestPage() {
  const [results, setResults] = useState<ResultsData | null>(null);
  useEffect(() => {
    fetch("/data/results.json").then((r) => r.json()).then(setResults).catch(() => {});
  }, []);

  const chartData = results
    ? Object.entries(results.platforms)
        .filter(([, p]) => p.status !== "failed" && p.benchmarks?.ingest)
        .map(([name, p]) => {
          const ingest = p.benchmarks.ingest as IngestResult;
          return {
            platform: name,
            nodes_per_sec: Math.round(ingest.nodes_per_sec || 0),
            edges_per_sec: Math.round(ingest.edges_per_sec || 0),
            load_time: ingest.load_time_seconds || 0,
          };
        })
    : [];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-100">Data Ingestion</h1>
        <p className="text-gray-400 mt-1">
          Bulk loading 20,000 nodes and ~299K edges into each platform.
        </p>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <MetricBarChart
          title="Nodes per Second"
          data={chartData}
          bars={chartData.map((d) => ({
            dataKey: "nodes_per_sec",
            name: "Nodes/sec",
            color: PLATFORM_INFO[d.platform]?.color || "#888",
          })).slice(0, 1).concat([{ dataKey: "nodes_per_sec", name: "Nodes/sec", color: "#3b82f6" }]).slice(1)}
          yLabel="nodes/sec"
        />
        <MetricBarChart
          title="Edges per Second"
          data={chartData}
          bars={[{ dataKey: "edges_per_sec", name: "Edges/sec", color: "#06b6d4" }]}
          yLabel="edges/sec"
        />
      </div>

      <MetricBarChart
        title="Total Load Time (seconds)"
        data={chartData}
        bars={[{ dataKey: "load_time", name: "Load Time (s)", color: "#8b5cf6" }]}
        yLabel="seconds"
        height={300}
      />

      {/* Data Table */}
      <div className="glass-card p-6">
        <h3 className="text-lg font-semibold text-gray-200 mb-4">Ingestion Results</h3>
        <div className="overflow-x-auto">
          <table className="data-table">
            <thead>
              <tr>
                <th>Platform</th>
                <th>Nodes Loaded</th>
                <th>Edges Loaded</th>
                <th>Load Time (s)</th>
                <th>Nodes/sec</th>
                <th>Edges/sec</th>
              </tr>
            </thead>
            <tbody>
              {chartData.map((row) => (
                <tr key={row.platform}>
                  <td className="font-semibold" style={{ color: PLATFORM_INFO[row.platform]?.color }}>
                    {PLATFORM_INFO[row.platform]?.name || row.platform}
                  </td>
                  <td className="font-mono">{(20000).toLocaleString()}</td>
                  <td className="font-mono">{(298871).toLocaleString()}</td>
                  <td className="font-mono">{row.load_time.toFixed(1)}</td>
                  <td className="font-mono">{row.nodes_per_sec.toLocaleString()}</td>
                  <td className="font-mono">{row.edges_per_sec.toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
