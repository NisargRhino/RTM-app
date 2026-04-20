"use client";

import { useEffect, useState } from "react";
import { ArrowLeft, Download, Phone, Video, CheckCircle, XCircle, AlertTriangle, TrendingUp, TrendingDown, Minus } from "lucide-react";
import { TrendsChart } from "./TrendsChart";
import { LogInteractionModal } from "./LogInteractionModal";

const API = "http://localhost:8000";

export function PatientDetail({
  patientId,
  overview,
  onBack,
}: {
  patientId: number;
  overview: any;
  onBack: () => void;
}) {
  const [trends, setTrends] = useState<any>(null);
  const [interactions, setInteractions] = useState<any[]>([]);
  const [checkins, setCheckins] = useState<any[]>([]);
  const [billing, setBilling] = useState(overview?.billing);
  const [showModal, setShowModal] = useState(false);

  useEffect(() => {
    async function load() {
      const [t, i, c] = await Promise.all([
        fetch(`${API}/checkins/patient/${patientId}/trends`).then((r) => r.json()),
        fetch(`${API}/interactions/patient/${patientId}`).then((r) => r.json()),
        fetch(`${API}/checkins/patient/${patientId}?limit=10`).then((r) => r.json()),
      ]);
      setTrends(t);
      setInteractions(i);
      setCheckins(c);
    }
    load();
  }, [patientId]);

  const { patient, stats } = overview;

  async function handleInteractionLogged() {
    setShowModal(false);
    const [i, b] = await Promise.all([
      fetch(`${API}/interactions/patient/${patientId}`).then((r) => r.json()),
      fetch(`${API}/patients/${patientId}/billing-summary`).then((r) => r.json()),
    ]);
    setInteractions(i);
    setBilling(b);
  }

  const recovery = billing?.recovery_score;
  const riskFlags: any[] = billing?.risk_flags ?? [];

  return (
    <div className="max-w-5xl mx-auto p-6">
      {/* Back + actions */}
      <div className="flex items-center justify-between mb-6">
        <button onClick={onBack} className="flex items-center gap-2 text-sm text-gray-600 hover:text-gray-900">
          <ArrowLeft className="w-4 h-4" />
          All patients
        </button>
        <div className="flex gap-2">
          <button
            onClick={() => setShowModal(true)}
            className="flex items-center gap-2 px-3 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-200 rounded-lg hover:bg-gray-50"
          >
            <Phone className="w-4 h-4" />
            Log interaction
          </button>
          <a
            href={`${API}/reports/${patientId}/pdf`}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-2 px-3 py-2 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700"
          >
            <Download className="w-4 h-4" />
            Download RTM Report
          </a>
        </div>
      </div>

      {/* Patient header */}
      <div className="bg-white rounded-xl border border-gray-200 p-5 mb-5">
        <h2 className="text-xl font-semibold text-gray-900 mb-1">{patient.name}</h2>
        <p className="text-sm text-gray-500">{patient.surgery_type} · Surgery: {patient.surgery_date} · Day {patient.days_since_surgery} post-op</p>
        <div className="grid grid-cols-4 gap-4 mt-4">
          <StatBox label="Avg pain" value={`${stats.avg_pain_score ?? "—"} / 10`} />
          <StatBox label="Exercise adherence" value={`${stats.exercise_adherence_pct}%`} />
          <StatBox label="Total check-ins" value={stats.total_checkins} />
          <StatBox label="Last steps" value={stats.latest_steps?.toLocaleString() ?? "—"} />
        </div>
      </div>

      {/* Risk flags */}
      {riskFlags.length > 0 && (
        <div className="mb-5 space-y-2">
          {riskFlags.map((f: any, i: number) => (
            <div
              key={i}
              className={`flex items-start gap-3 px-4 py-3 rounded-lg border text-sm ${
                f.level === "high"
                  ? "bg-red-50 border-red-200 text-red-800"
                  : "bg-amber-50 border-amber-200 text-amber-800"
              }`}
            >
              <AlertTriangle className={`w-4 h-4 flex-shrink-0 mt-0.5 ${f.level === "high" ? "text-red-500" : "text-amber-500"}`} />
              <span className="font-medium">{f.message}</span>
            </div>
          ))}
        </div>
      )}

      {/* Trends chart — full width */}
      <div className="bg-white rounded-xl border border-gray-200 p-5 mb-5">
        <h3 className="font-semibold text-gray-900 mb-3">Recovery Trends</h3>
        {trends ? <TrendsChart trends={trends} /> : <div className="h-48 flex items-center justify-center text-gray-400 text-sm">Loading…</div>}
      </div>

      {/* Recovery score + billing — side by side */}
      <div className="grid grid-cols-2 gap-5 mb-5">
        {/* Recovery Score */}
        {recovery?.score !== null && recovery?.score !== undefined ? (
          <div className="bg-white rounded-xl border border-gray-200 p-5">
            <h3 className="font-semibold text-gray-900 mb-3">Recovery Score</h3>
            <div className="flex items-end gap-2 mb-3">
              <span className="text-4xl font-bold text-blue-600">{recovery.score}</span>
              <span className="text-gray-400 text-sm mb-1">/100</span>
              <span className={`ml-auto text-xl font-bold px-2 py-0.5 rounded ${
                recovery.grade === "A" ? "bg-green-100 text-green-700" :
                recovery.grade === "B" ? "bg-blue-100 text-blue-700" :
                recovery.grade === "C" ? "bg-amber-100 text-amber-700" :
                "bg-red-100 text-red-700"
              }`}>{recovery.grade}</span>
            </div>
            <TrendBadge trend={recovery.trend} />
            <div className="mt-3 space-y-1.5">
              {Object.entries(recovery.components ?? {}).map(([k, v]: [string, any]) => (
                <div key={k}>
                  <div className="flex justify-between text-xs text-gray-500 mb-0.5">
                    <span>{k.replace(/_/g, " ")}</span>
                    <span className="font-medium text-gray-700">{v}/25</span>
                  </div>
                  <div className="h-1.5 bg-gray-100 rounded-full">
                    <div className="h-1.5 rounded-full bg-blue-400" style={{ width: `${(v / 25) * 100}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </div>
        ) : <div />}

        {/* Billing panel */}
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <h3 className="font-semibold text-gray-900 mb-1">RTM Billing</h3>
          <p className="text-xs text-gray-400 mb-3">Period: {billing?.period_start} → {billing?.period_end}</p>

          <div className="mb-4">
            <div className="flex justify-between text-xs text-gray-500 mb-1">
              <span>Monitoring days</span>
              <span className="font-medium text-gray-900">{billing?.monitoring_days} / {billing?.monitoring_days_target}</span>
            </div>
            <div className="h-2 bg-gray-100 rounded-full">
              <div
                className="h-2 rounded-full bg-blue-500 transition-all"
                style={{ width: `${Math.min(100, (billing?.monitoring_days / billing?.monitoring_days_target) * 100)}%` }}
              />
            </div>
          </div>

          <p className="text-xs text-gray-500 mb-1">Clinician time: <strong>{billing?.clinician_minutes} min</strong></p>

          <div className="mt-4 space-y-2">
            {billing?.all_cpt_codes?.map((c: any, i: number) => (
              <div key={i} className={`flex items-start gap-2 p-2 rounded-lg text-xs ${c.eligible ? "bg-green-50" : "bg-gray-50"}`}>
                {c.eligible
                  ? <CheckCircle className="w-3.5 h-3.5 text-green-600 flex-shrink-0 mt-0.5" />
                  : <XCircle className="w-3.5 h-3.5 text-gray-400 flex-shrink-0 mt-0.5" />}
                <div>
                  <span className={`font-bold ${c.eligible ? "text-green-800" : "text-gray-500"}`}>{c.code}</span>
                  <span className={c.eligible ? "text-green-700" : "text-gray-400"}> · {c.reimbursement}</span>
                  <p className={`mt-0.5 ${c.eligible ? "text-green-600" : "text-gray-400"}`}>{c.reason}</p>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-4 pt-3 border-t border-gray-100">
            <p className="text-xs text-gray-500">Estimated reimbursement</p>
            <p className="text-xl font-bold text-blue-600">{billing?.estimated_reimbursement}</p>
          </div>
        </div>
      </div>

      {/* Recent check-ins */}
      <div className="bg-white rounded-xl border border-gray-200 p-5 mt-5">
        <h3 className="font-semibold text-gray-900 mb-4">Recent Check-ins</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-xs text-gray-400 border-b border-gray-100">
                <th className="pb-2 font-medium">Date</th>
                <th className="pb-2 font-medium">Pain</th>
                <th className="pb-2 font-medium">Exercises</th>
                <th className="pb-2 font-medium">Steps</th>
                <th className="pb-2 font-medium">HR</th>
                <th className="pb-2 font-medium">Sleep</th>
                <th className="pb-2 font-medium">SpO₂</th>
                <th className="pb-2 font-medium">Notes</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {checkins.map((c: any) => (
                <tr key={c.id} className="hover:bg-gray-50">
                  <td className="py-2.5 text-gray-600">{c.checkin_date}</td>
                  <td className="py-2.5">
                    <span className={`font-semibold ${c.pain_score >= 7 ? "text-red-600" : c.pain_score >= 4 ? "text-amber-600" : "text-green-600"}`}>
                      {c.pain_score}
                    </span>
                    <span className="text-gray-400"> /10</span>
                  </td>
                  <td className="py-2.5">
                    {c.exercises_completed
                      ? <span className="text-green-600 font-medium">Yes</span>
                      : <span className="text-red-500">No</span>}
                  </td>
                  <td className="py-2.5 text-gray-700">{c.steps?.toLocaleString() ?? "—"}</td>
                  <td className="py-2.5 text-gray-700">{c.heart_rate_avg ? `${c.heart_rate_avg.toFixed(0)} bpm` : "—"}</td>
                  <td className="py-2.5 text-gray-700">{c.sleep_hours != null ? `${c.sleep_hours.toFixed(1)} hr` : "—"}</td>
                  <td className="py-2.5 text-gray-700">
                    {c.extra_metrics?.oxygen_saturation != null
                      ? <span className={c.extra_metrics.oxygen_saturation < 94 ? "text-red-600 font-semibold" : "text-gray-700"}>
                          {c.extra_metrics.oxygen_saturation.toFixed(0)}%
                        </span>
                      : "—"}
                  </td>
                  <td className="py-2.5 text-gray-500 max-w-xs truncate">{c.symptoms ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Interactions */}
      <div className="bg-white rounded-xl border border-gray-200 p-5 mt-5">
        <h3 className="font-semibold text-gray-900 mb-4">Logged Interactions</h3>
        {interactions.length === 0 ? (
          <p className="text-sm text-gray-400">No interactions logged yet.</p>
        ) : (
          <div className="space-y-3">
            {interactions.map((i: any) => (
              <div key={i.id} className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
                {i.interaction_type === "video"
                  ? <Video className="w-4 h-4 text-blue-500 mt-0.5 flex-shrink-0" />
                  : <Phone className="w-4 h-4 text-purple-500 mt-0.5 flex-shrink-0" />}
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 capitalize">{i.interaction_type} call · {i.duration_minutes} min</p>
                  <p className="text-xs text-gray-400">{i.interaction_date}</p>
                  {i.notes && <p className="text-xs text-gray-600 mt-1">{i.notes}</p>}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {showModal && (
        <LogInteractionModal
          patientId={patientId}
          onClose={() => setShowModal(false)}
          onLogged={handleInteractionLogged}
        />
      )}
    </div>
  );
}

function StatBox({ label, value }: { label: string; value: any }) {
  return (
    <div className="bg-gray-50 rounded-lg p-3">
      <p className="text-xs text-gray-400">{label}</p>
      <p className="text-lg font-semibold text-gray-900">{value}</p>
    </div>
  );
}

function TrendBadge({ trend }: { trend: string }) {
  if (trend === "improving")
    return <span className="flex items-center gap-1 text-xs text-green-600 font-medium"><TrendingDown className="w-3.5 h-3.5" /> Pain improving</span>;
  if (trend === "declining")
    return <span className="flex items-center gap-1 text-xs text-red-600 font-medium"><TrendingUp className="w-3.5 h-3.5" /> Pain worsening</span>;
  if (trend === "stable")
    return <span className="flex items-center gap-1 text-xs text-gray-500 font-medium"><Minus className="w-3.5 h-3.5" /> Stable</span>;
  return <span className="text-xs text-gray-400">Insufficient data</span>;
}
