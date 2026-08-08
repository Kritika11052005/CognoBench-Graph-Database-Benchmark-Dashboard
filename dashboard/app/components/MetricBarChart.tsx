"use client";

import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer,
} from "recharts";

interface MetricBarChartProps {
  data: Record<string, unknown>[];
  bars: { dataKey: string; name: string; color: string }[];
  xKey?: string;
  yLabel?: string;
  title?: string;
  height?: number;
}

interface CustomTooltipProps {
  active?: boolean;
  payload?: Array<{
    name?: string;
    value?: number | string;
    color?: string;
  }>;
  label?: string;
}

function CustomTooltip({ active, payload, label }: CustomTooltipProps) {
  if (!active || !payload?.length) return null;
  return (
    <div className="rounded-xl px-4 py-3 shadow-2xl border"
      style={{ background: "#1a1f2e", borderColor: "rgba(255,255,255,0.1)" }}>
      <p className="text-sm font-semibold mb-2 text-gray-300">{label}</p>
      {payload.map((entry, i) => (
        <div key={i} className="flex items-center gap-2 text-sm">
          <span className="w-3 h-3 rounded-full" style={{ background: entry.color }} />
          <span className="text-gray-400">{entry.name}:</span>
          <span className="font-mono font-semibold text-white">
            {typeof entry.value === "number" ? entry.value.toLocaleString(undefined, { maximumFractionDigits: 2 }) : entry.value}
          </span>
        </div>
      ))}
    </div>
  );
}

export default function MetricBarChart({
  data, bars, xKey = "platform", yLabel, title, height = 400,
}: MetricBarChartProps) {
  return (
    <div className="chart-container">
      {title && (
        <h3 className="text-lg font-semibold mb-4 text-gray-200">{title}</h3>
      )}
      <ResponsiveContainer width="100%" height={height}>
        <BarChart data={data} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
          <XAxis dataKey={xKey} tick={{ fill: "#9ca3af", fontSize: 12 }} />
          <YAxis
            tick={{ fill: "#9ca3af", fontSize: 12 }}
            label={yLabel ? {
              value: yLabel, angle: -90, position: "insideLeft",
              style: { fill: "#6b7280", fontSize: 12 },
            } : undefined}
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend
            wrapperStyle={{ paddingTop: 16 }}
            iconType="circle"
            formatter={(value) => <span className="text-sm text-gray-400">{value}</span>}
          />
          {bars.map((bar) => (
            <Bar
              key={bar.dataKey}
              dataKey={bar.dataKey}
              name={bar.name}
              fill={bar.color}
              radius={[6, 6, 0, 0]}
              maxBarSize={60}
            />
          ))}
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
