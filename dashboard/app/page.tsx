import { PatientList } from "@/components/PatientList";

export default function Home() {
  return (
    <main className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center gap-3">
        <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
          <span className="text-white text-xs font-bold">RTM</span>
        </div>
        <div>
          <h1 className="text-lg font-semibold text-gray-900">RTM Platform</h1>
          <p className="text-xs text-gray-500">Dr. Harman Brah · Harman Brah Clinic</p>
        </div>
      </header>
      <PatientList />
    </main>
  );
}
