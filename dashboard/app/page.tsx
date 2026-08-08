"use client";

import { useEffect, useState } from "react";
import PlatformCard from "./components/PlatformCard";
import { ResultsData, InsightsData } from "./lib/types";

export default function OverviewPage() {
  const [results, setResults] = useState<ResultsData | null>(null);

  useEffect(() => {
    fetch("/data/results.json")
      .then((r) => r.json())
      .then(setResults)
      .catch(() => setResults(null));
  }, []);

  const platforms = results?.platforms
    ? Object.keys(results.platforms)
    : ["CognoDB", "Neo4j", "Memgraph", "ArangoDB", "FalkorDB"];

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold gradient-text">
          CognoBench Dashboard
        </h1>
        <p className="text-gray-400 mt-2 max-w-2xl">
          Comprehensive benchmarking of 5 managed graph databases on the SNAP Pokec
          social network dataset (20,000 nodes, ~299K edges).
        </p>
      </div>

      {/* Caveat Banner */}
      <div className="caveat-banner">
        <div className="flex items-start gap-3">
          <svg className="w-5 h-5 text-amber-400 mt-0.5 flex-shrink-0" fill="none"
            viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round"
              d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.999L13.732 4.001c-.77-1.333-2.694-1.333-3.464 0L3.34 16.001C2.57 17.334 3.532 19 5.072 19z" />
          </svg>
          <div>
            <h3 className="text-sm font-semibold text-amber-300">
              Resource Asymmetry Warning
            </h3>
            <p className="text-sm text-amber-200/80 mt-1">
              These platforms run on <strong>different resource tiers</strong>.
              Memgraph Cloud has 2 GB RAM / 2 vCPU vs. CognoDB&apos;s 512 MB / 0.5 vCPU
              (a 4x difference). Direct performance comparisons should account for this.
              See the <a href="/methodology" className="underline font-medium">Methodology</a> page
              for full details.
            </p>
          </div>
        </div>
      </div>

      {/* Platform Cards Grid */}
      <div>
        <h2 className="text-xl font-semibold text-gray-200 mb-4">Platforms Under Test</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 2xl:grid-cols-5 gap-5">
          {platforms.map((name) => (
            <PlatformCard
              key={name}
              name={name}
              status={results?.platforms?.[name]?.status || "pending"}
            />
          ))}
        </div>
      </div>

      {/* Dataset Info */}
      <div className="glass-card p-6">
        <h2 className="text-lg font-semibold text-gray-200 mb-4">Dataset Summary</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
          <div>
            <p className="text-xs text-gray-500 uppercase tracking-wider">Source</p>
            <p className="text-lg font-semibold text-gray-200 mt-1">SNAP Pokec</p>
          </div>
          <div>
            <p className="text-xs text-gray-500 uppercase tracking-wider">Nodes</p>
            <p className="text-lg font-semibold text-cyan-400 mt-1 font-mono">20,000</p>
          </div>
          <div>
            <p className="text-xs text-gray-500 uppercase tracking-wider">Edges</p>
            <p className="text-lg font-semibold text-blue-400 mt-1 font-mono">298,871</p>
          </div>
          <div>
            <p className="text-xs text-gray-500 uppercase tracking-wider">Method</p>
            <p className="text-lg font-semibold text-gray-200 mt-1">Induced Subgraph</p>
          </div>
        </div>
        <p className="text-sm text-gray-500 mt-4">
          First 20,000 node IDs sampled, keeping only edges where both endpoints are in the set.
          Profile attributes extracted: id, public, completion_pct, gender, region, age.
        </p>
      </div>

      {/* Quick Stats */}
      {results && (
        <div className="glass-card p-6">
          <h2 className="text-lg font-semibold text-gray-200 mb-4">Benchmark Configuration</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            <div>
              <p className="text-xs text-gray-500 uppercase tracking-wider">Random Seed</p>
              <p className="text-lg font-mono text-gray-200 mt-1">{results.meta.random_seed}</p>
            </div>
            <div>
              <p className="text-xs text-gray-500 uppercase tracking-wider">Iterations</p>
              <p className="text-lg font-mono text-gray-200 mt-1">{results.meta.iterations}</p>
            </div>
            <div>
              <p className="text-xs text-gray-500 uppercase tracking-wider">Timestamp</p>
              <p className="text-sm text-gray-200 mt-1">{new Date(results.meta.timestamp).toLocaleString()}</p>
            </div>
            <div>
              <p className="text-xs text-gray-500 uppercase tracking-wider">Platforms</p>
              <p className="text-lg font-mono text-gray-200 mt-1">{Object.keys(results.platforms).length}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
