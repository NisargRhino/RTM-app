"use client";

import { useEffect, useState } from "react";
import { PatientCard } from "./PatientCard";
import { PatientDetail } from "./PatientDetail";

const API = "http://localhost:8000";

export function PatientList() {
  const [overviews, setOverviews] = useState<any[]>([]);
  const [selected, setSelected] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      const res = await fetch(`${API}/patients/?therapist_id=1`);
      const patients = await res.json();
      const details = await Promise.all(
        patients.map((p: any) => fetch(`${API}/patients/${p.id}/overview`).then((r) => r.json()))
      );
      setOverviews(details);
      setLoading(false);
    }
    load();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600" />
      </div>
    );
  }

  if (selected !== null) {
    const overview = overviews.find((o) => o.patient.id === selected);
    return (
      <PatientDetail
        patientId={selected}
        overview={overview}
        onBack={() => setSelected(null)}
      />
    );
  }

  return (
    <div className="max-w-5xl mx-auto p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-xl font-semibold text-gray-900">Active Patients</h2>
          <p className="text-sm text-gray-500">{overviews.length} patients enrolled in RTM</p>
        </div>
      </div>
      <div className="grid gap-4">
        {overviews.map((o) => (
          <PatientCard key={o.patient.id} overview={o} onClick={() => setSelected(o.patient.id)} />
        ))}
      </div>
    </div>
  );
}
