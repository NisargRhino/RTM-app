"use client";

import { ChevronRight, Activity, AlertCircle, CheckCircle } from "lucide-react";

export function PatientCard({ overview, onClick }: { overview: any; onClick: () => void }) {
  const { patient, stats, billing } = overview;
  const monitoringPct = Math.min(100, Math.round((billing.monitoring_days / billing.monitoring_days_target) * 100));
  const eligible = billing.eligible_cpt_codes.length > 0;

  return (
    <button
      onClick={onClick}
      className="bg-white rounded-xl border border-gray-200 p-5 text-left hover:border-blue-300 hover:shadow-sm transition-all group"
    >
      <div className="flex items-start justify-between gap-4">
        {/* Left: patient info */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <h3 className="font-semibold text-gray-900">{patient.name}</h3>
            {eligible ? (
              <span className="flex items-center gap-1 text-xs font-medium text-green-700 bg-green-50 border border-green-200 px-2 py-0.5 rounded-full">
                <CheckCircle className="w-3 h-3" />
                Billing ready
              </span>
            ) : billing.monitoring_days < 2 ? (
              <span className="flex items-center gap-1 text-xs font-medium text-amber-700 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded-full">
                <AlertCircle className="w-3 h-3" />
                Needs monitoring
              </span>
            ) : null}
          </div>
          <p className="text-sm text-gray-500 mb-3">{patient.surgery_type} · Day {patient.days_since_surgery} post-op</p>

          {/* Stats row */}
          <div className="flex gap-6 text-sm">
            <div>
              <span className="text-gray-400 text-xs">Pain avg</span>
              <p className="font-semibold text-gray-900">{stats.avg_pain_score ?? "—"} / 10</p>
            </div>
            <div>
              <span className="text-gray-400 text-xs">Adherence</span>
              <p className="font-semibold text-gray-900">{stats.exercise_adherence_pct}%</p>
            </div>
            <div>
              <span className="text-gray-400 text-xs">Last steps</span>
              <p className="font-semibold text-gray-900">{stats.latest_steps?.toLocaleString() ?? "—"}</p>
            </div>
            <div>
              <span className="text-gray-400 text-xs">Est. billing</span>
              <p className="font-semibold text-blue-600">{billing.estimated_reimbursement}</p>
            </div>
          </div>
        </div>

        {/* Right: monitoring progress */}
        <div className="flex items-center gap-4">
          <div className="text-right">
            <p className="text-xs text-gray-400 mb-1">Monitoring days</p>
            <p className="text-sm font-semibold text-gray-900">
              {billing.monitoring_days} / {billing.monitoring_days_target}
            </p>
            <div className="w-24 h-1.5 bg-gray-100 rounded-full mt-1">
              <div
                className={`h-1.5 rounded-full ${monitoringPct >= 100 ? "bg-green-500" : "bg-blue-500"}`}
                style={{ width: `${monitoringPct}%` }}
              />
            </div>
          </div>
          <ChevronRight className="w-4 h-4 text-gray-400 group-hover:text-blue-600 transition-colors flex-shrink-0" />
        </div>
      </div>
    </button>
  );
}
