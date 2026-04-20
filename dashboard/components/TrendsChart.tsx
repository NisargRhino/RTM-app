"use client";

import { useState } from "react";
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from "recharts";

// ── Metric catalogue ──────────────────────────────────────────────────────────

type MetricDef = { key: string; label: string; unit: string; color: string };

const CATEGORIES: { label: string; metrics: MetricDef[] }[] = [
  {
    label: "Pain & Recovery",
    metrics: [
      { key: "pain", label: "Pain Score", unit: "/10", color: "#ef4444" },
    ],
  },
  {
    label: "Activity",
    metrics: [
      { key: "steps",              label: "Steps",            unit: "steps",  color: "#3b82f6" },
      { key: "active_energy_kcal", label: "Active Calories",  unit: "kcal",   color: "#f97316" },
      { key: "exercise_minutes",   label: "Exercise Minutes", unit: "min",    color: "#22c55e" },
      { key: "distance_km",        label: "Distance",         unit: "km",     color: "#06b6d4" },
      { key: "basal_energy_kcal",  label: "Basal Energy",     unit: "kcal",   color: "#84cc16" },
      { key: "flights_climbed",    label: "Flights Climbed",  unit: "floors", color: "#a855f7" },
    ],
  },
  {
    label: "Cardiovascular",
    metrics: [
      { key: "heart_rate",               label: "Heart Rate",          unit: "bpm", color: "#ec4899" },
      { key: "resting_heart_rate",        label: "Resting HR",          unit: "bpm", color: "#f43f5e" },
      { key: "walking_heart_rate_avg",    label: "Walking HR",          unit: "bpm", color: "#fb7185" },
      { key: "heart_rate_variability",    label: "HRV",                 unit: "ms",  color: "#be185d" },
      { key: "vo2_max",                   label: "VO₂ Max",             unit: "ml/kg/min", color: "#9f1239" },
    ],
  },
  {
    label: "Mobility",
    metrics: [
      { key: "walking_speed",         label: "Walking Speed",       unit: "km/h",  color: "#6366f1" },
      { key: "walking_step_length",   label: "Step Length",         unit: "m",     color: "#8b5cf6" },
      { key: "walking_asymmetry",     label: "Gait Asymmetry",      unit: "%",     color: "#a78bfa" },
      { key: "walking_double_support",label: "Double Support",      unit: "%",     color: "#7c3aed" },
      { key: "stair_ascent_speed",    label: "Stair Ascent",        unit: "m/s",   color: "#4f46e5" },
      { key: "stair_descent_speed",   label: "Stair Descent",       unit: "m/s",   color: "#4338ca" },
      { key: "six_min_walk_distance", label: "6-Min Walk",          unit: "m",     color: "#3730a3" },
    ],
  },
  {
    label: "Vitals",
    metrics: [
      { key: "oxygen_saturation",  label: "SpO₂",            unit: "%",    color: "#0891b2" },
      { key: "respiratory_rate",   label: "Respiratory Rate", unit: "br/m", color: "#0e7490" },
      { key: "body_temperature",   label: "Body Temp",        unit: "°C",   color: "#0f766e" },
    ],
  },
  {
    label: "Sleep",
    metrics: [
      { key: "sleep_hours",       label: "Total Sleep",  unit: "hr", color: "#6d28d9" },
      { key: "sleep_deep_hours",  label: "Deep Sleep",   unit: "hr", color: "#5b21b6" },
      { key: "sleep_rem_hours",   label: "REM Sleep",    unit: "hr", color: "#4c1d95" },
      { key: "sleep_core_hours",  label: "Core Sleep",   unit: "hr", color: "#7c3aed" },
    ],
  },
  {
    label: "Body",
    metrics: [
      { key: "weight_kg",       label: "Weight",       unit: "kg", color: "#78716c" },
      { key: "bmi",             label: "BMI",          unit: "",   color: "#57534e" },
      { key: "body_fat_pct",    label: "Body Fat",     unit: "%",  color: "#44403c" },
      { key: "lean_mass_kg",    label: "Lean Mass",    unit: "kg", color: "#292524" },
    ],
  },
];

// ── Component ─────────────────────────────────────────────────────────────────

export function TrendsChart({ trends }: { trends: any }) {
  const [catIdx, setCatIdx] = useState(0);
  const [metricKey, setMetricKey] = useState<string>("pain");

  // Determine which metrics in the selected category actually have data
  const series: Record<string, (number | null)[]> = trends.series ?? {};
  const dates: string[] = trends.dates ?? [];

  function hasData(key: string) {
    const arr = key === "pain"
      ? trends.pain_scores
      : key === "heart_rate"
      ? trends.heart_rate
      : series[key];
    return Array.isArray(arr) && arr.some((v: any) => v !== null && v !== undefined);
  }

  const currentCat = CATEGORIES[catIdx];
  const availableMetrics = currentCat.metrics.filter((m) => hasData(m.key));

  // Auto-select first available metric when switching categories
  function handleCatChange(idx: number) {
    setCatIdx(idx);
    const available = CATEGORIES[idx].metrics.filter((m) => hasData(m.key));
    if (available.length > 0) setMetricKey(available[0].key);
  }

  const selectedMetric =
    currentCat.metrics.find((m) => m.key === metricKey) ??
    currentCat.metrics[0];

  function getValues(key: string): (number | null)[] {
    if (key === "pain") return trends.pain_scores ?? [];
    if (key === "heart_rate") return trends.heart_rate ?? [];
    return series[key] ?? [];
  }

  const chartData = dates.map((d: string, i: number) => ({
    date: d.slice(5),
    value: getValues(selectedMetric.key)[i] ?? null,
  }));

  const hasAnyData = availableMetrics.length > 0;

  return (
    <div>
      {/* Category tabs */}
      <div className="flex flex-wrap gap-1.5 mb-2">
        {CATEGORIES.map((cat, idx) => (
          <button
            key={cat.label}
            onClick={() => handleCatChange(idx)}
            className={`px-2.5 py-1 text-xs rounded-full font-medium transition-colors ${
              catIdx === idx
                ? "bg-blue-600 text-white"
                : "bg-gray-100 text-gray-600 hover:bg-gray-200"
            }`}
          >
            {cat.label}
          </button>
        ))}
      </div>

      {/* Metric selector within category */}
      {availableMetrics.length > 1 && (
        <div className="flex flex-wrap gap-1 mb-2">
          {availableMetrics.map((m) => (
            <button
              key={m.key}
              onClick={() => setMetricKey(m.key)}
              className={`px-2 py-0.5 text-xs rounded font-medium border transition-colors ${
                metricKey === m.key
                  ? "border-transparent text-white"
                  : "border-gray-200 text-gray-500 hover:border-gray-300"
              }`}
              style={metricKey === m.key ? { backgroundColor: m.color } : {}}
            >
              {m.label}
            </button>
          ))}
        </div>
      )}

      {!hasAnyData ? (
        <div className="h-48 flex items-center justify-center text-gray-400 text-sm">
          No {currentCat.label.toLowerCase()} data recorded yet
        </div>
      ) : (
        <>
          <p className="text-xs text-gray-400 mb-0.5">
            {selectedMetric.label}{selectedMetric.unit ? ` (${selectedMetric.unit})` : ""}
          </p>
          <ResponsiveContainer width="100%" height={180}>
            <LineChart data={chartData} margin={{ top: 4, right: 8, bottom: 0, left: -10 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
              <XAxis dataKey="date" tick={{ fontSize: 10, fill: "#9ca3af" }} tickLine={false} />
              <YAxis
                domain={selectedMetric.key === "pain" ? [0, 10] : ["auto", "auto"]}
                tick={{ fontSize: 10, fill: "#9ca3af" }}
                tickLine={false}
                axisLine={false}
              />
              <Tooltip
                contentStyle={{ fontSize: 11, borderRadius: 8, border: "1px solid #e5e7eb" }}
                labelStyle={{ fontWeight: 600, color: "#111827" }}
                formatter={(v: any) =>
                  v !== null ? [`${typeof v === "number" ? v.toFixed(1).replace(/\.0$/, "") : v} ${selectedMetric.unit}`, selectedMetric.label] : ["—", selectedMetric.label]
                }
              />
              <Line
                type="monotone"
                dataKey="value"
                stroke={selectedMetric.color}
                strokeWidth={2}
                dot={{ r: 3, fill: selectedMetric.color }}
                activeDot={{ r: 5 }}
                connectNulls={false}
                name={selectedMetric.label}
              />
            </LineChart>
          </ResponsiveContainer>
        </>
      )}
    </div>
  );
}
