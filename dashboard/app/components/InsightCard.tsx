"use client";

import { InsightEntry } from "../lib/types";

interface InsightCardProps {
  metric: string;
  insight: InsightEntry;
}

const METRIC_LABELS: Record<string, string> = {
  ingest: "Data Ingestion",
  traversal_1hop: "1-Hop Traversal",
  traversal_2hop: "2-Hop Traversal",
  traversal_3hop: "3-Hop Traversal",
  lookup_point: "Point Lookup",
  lookup_indexed: "Indexed Lookup",
  aggregation: "Aggregation",
  mixed_workload: "Mixed Workload",
  footprint: "Storage Footprint",
  overall: "Overall Analysis",
};

export default function InsightCard({ metric, insight }: InsightCardProps) {
  const label = METRIC_LABELS[metric] || metric;

  return (
    <div className="glass-card p-6 space-y-4">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl flex items-center justify-center"
          style={{
            background: "linear-gradient(135deg, rgba(139, 92, 246, 0.2), rgba(59, 130, 246, 0.2))",
            border: "1px solid rgba(139, 92, 246, 0.2)",
          }}>
          <svg className="w-5 h-5 text-purple-400" fill="none" viewBox="0 0 24 24"
            stroke="currentColor" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round"
              d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
          </svg>
        </div>
        <div>
          <h3 className="text-base font-semibold text-gray-200">{label}</h3>
          <span className="metric-badge bg-purple-500/10 text-purple-400 border border-purple-500/20">
            AI Generated
          </span>
        </div>
      </div>

      <div>
        <h4 className="text-sm font-medium text-gray-400 mb-1.5">Summary</h4>
        <p className="text-sm text-gray-300 leading-relaxed">{insight.summary}</p>
      </div>

      <div className="pt-2 border-t" style={{ borderColor: "rgba(255,255,255,0.05)" }}>
        <h4 className="text-sm font-medium text-gray-400 mb-1.5">Hypothesis</h4>
        <p className="text-sm text-gray-300 leading-relaxed">{insight.hypothesis}</p>
      </div>
    </div>
  );
}
