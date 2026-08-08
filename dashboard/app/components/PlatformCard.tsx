"use client";

import { PLATFORM_INFO } from "../lib/types";

interface PlatformCardProps {
  name: string;
  status?: string;
}

export default function PlatformCard({ name, status = "ok" }: PlatformCardProps) {
  const info = PLATFORM_INFO[name];
  if (!info) return null;

  const statusColor = status === "ok" || status === "pending"
    ? "#10b981"
    : status === "failed"
      ? "#f43f5e"
      : "#f59e0b";

  return (
    <div className="glass-card p-6 relative overflow-hidden group">
      {/* Gradient accent line */}
      <div className="absolute top-0 left-0 right-0 h-1 rounded-t-2xl"
        style={{ background: `linear-gradient(90deg, ${info.color}, ${info.color}88)` }} />

      {/* Status indicator */}
      <div className="flex items-start justify-between gap-2 mb-4">
        <h3 className="text-base font-bold leading-tight" style={{ color: info.color }}>
          {info.name}
        </h3>
        <span className="flex items-center gap-1.5 text-xs font-medium shrink-0 px-2 py-1 rounded-full bg-gray-900/60 border border-gray-800"
          style={{ color: statusColor }}>
          <span className="w-2 h-2 rounded-full shrink-0 pulse-glow"
            style={{ background: statusColor }} />
          {status === "pending" ? "Pending" : status === "ok" ? "Connected" : "Failed"}
        </span>
      </div>

      {/* Specs */}
      <div className="space-y-3">
        <div className="border-t border-gray-800/60 pt-2.5">
          <span className="text-[11px] font-medium uppercase tracking-wider text-gray-500 block mb-0.5">Resources</span>
          <span className="text-gray-200 font-mono text-xs leading-normal block">{info.spec}</span>
        </div>
        <div className="border-t border-gray-800/60 pt-2.5">
          <span className="text-[11px] font-medium uppercase tracking-wider text-gray-500 block mb-0.5">Architecture</span>
          <span className="text-gray-300 text-xs leading-normal block">{info.architecture}</span>
        </div>
        <div className="border-t border-gray-800/60 pt-2.5">
          <span className="text-[11px] font-medium uppercase tracking-wider text-gray-500 block mb-0.5">Region</span>
          <span className="text-gray-300 text-xs leading-normal block">{info.region}</span>
        </div>
      </div>

      {/* Hover glow effect */}
      <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none"
        style={{
          background: `radial-gradient(circle at 50% 50%, ${info.color}08, transparent 70%)`,
        }} />
    </div>
  );
}
