# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

A Remote Therapeutic Monitoring (RTM) platform for post-operative physiotherapy patients. Three separate layers:

- **backend/** — Python FastAPI server, SQLite database, billing logic, PDF generation
- **dashboard/** — Next.js therapist web dashboard
- **patient-app/** — SwiftUI iOS app with Apple HealthKit integration

`basics.py` at the root is an unrelated Python scratch file — ignore it.

## Running the Project

### Backend
```bash
cd backend
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Reset and reseed the database:
```bash
cd backend && source venv/bin/activate && python seed.py
```

Interactive API docs: `http://localhost:8000/docs`

### Dashboard
```bash
cd dashboard
npm run dev          # dev server on port 3000
npm run build        # production build
npm run lint         # eslint
```

### iOS App
```bash
cd patient-app/RTMPatient
xcodegen generate    # regenerate .xcodeproj after changing project.yml
```
Then open `RTMPatient.xcodeproj` in Xcode and run. Requires the HealthKit capability in Signing & Capabilities.

**Important:** `APIClient.swift` hardcodes the backend IP. Update `baseURL` to the Mac's local IP when running on a real device.

## Architecture

### Backend
- `main.py` — registers all routers, creates DB tables on startup via `Base.metadata.create_all()`
- `models.py` — SQLAlchemy ORM models: `Therapist`, `Patient`, `CheckIn`, `Interaction`, `MonitoringDay`
- `database.py` — SQLite engine + `get_db()` dependency injected into all route handlers
- `routes/checkins.py` — `POST /checkins/` upserts both `CheckIn` (one per patient per day) and `MonitoringDay`; `GET /checkins/patient/{id}/trends` returns parallel arrays for all core fields plus every key found in `extra_metrics` blobs
- `routes/patients.py` — includes `GET /patients/{id}/overview` (summary stats + full billing summary) and `GET /patients/{id}/billing-summary`
- `routes/interactions.py` — `POST /interactions/` validates type is `"phone"` or `"video"` only
- `routes/reports.py` — `GET /reports/{id}/pdf` streams a ReportLab PDF; nothing is written to disk
- `services/billing.py` — all CPT eligibility logic plus `compute_recovery_score()` (0–100, graded A–D, four 25-pt components) and `compute_risk_flags()` (pain, adherence, steps, SpO₂, engagement thresholds)
- `services/pdf_generator.py` — generates RTM-compliant billing PDFs using ReportLab, returned as in-memory bytes

### iOS App
- `HealthKitManager.swift` — defines `allPhysioMetrics` (35+ `HealthMetricDefinition` entries covering mobility/gait, cardiovascular, activity, body, sleep, vitals); `collectAllMetrics()` runs all queries concurrently via `TaskGroup` and returns `[String: Double]`; `collectCoreData()` extracts the 6 legacy top-level fields for backward compatibility
- `CheckInView.swift` — entire patient UI; on `.task` runs `requestAuthorization()`, `collectAllMetrics()`, and `fetchBillingSummary()` concurrently; `submit()` calls `APIClient.submitCheckIn()` then refreshes billing; includes `AllMetricsView` (searchable sheet of all 35+ metrics grouped by category) and `BillingProgressCard`
- `APIClient.swift` — all networking; `submitCheckIn()` sends core HealthKit fields as top-level keys and the full `allMetrics` dict as `extra_metrics`; `BillingSummary` Codable struct decodes the billing endpoint response

### Dashboard
- `app/page.tsx` — shell layout with hardcoded therapist header; renders `<PatientList />`
- `PatientList.tsx` — fetches `GET /patients/?therapist_id=1` then parallel-fetches each patient's `/overview`; owns selected patient state and swaps in `<PatientDetail />`
- `PatientCard.tsx` — summary card showing pain avg, adherence %, steps, estimated billing, monitoring days progress bar, and billing-ready badge
- `PatientDetail.tsx` — on mount parallel-fetches trends, interactions, and checkins; after logging an interaction re-fetches both interactions and billing summary to update CPT badges live; renders risk flags, recovery score with component breakdown, billing panel, check-in table (includes SpO₂ from `extra_metrics`), and interaction log
- `TrendsChart.tsx` — category tabs (Pain & Recovery, Activity, Cardiovascular, Mobility, Vitals, Sleep, Body) with per-metric sub-selector; only shows metrics that have at least one non-null value in the series; uses Recharts `LineChart`
- `LogInteractionModal.tsx` — video/phone toggle, duration slider (5–60 min in 5-min steps), notes textarea; POSTs to `POST /interactions/` with hardcoded `therapist_id=1`

## Key Domain Rules

- **Billing period** is always the current calendar month (1st to today), not a rolling 30 days
- **CheckIn and MonitoringDay are both upserted** — re-submitting the same date updates the check-in record and is idempotent for MonitoringDay
- **Synchronous interaction** (phone or video call) is required for all treatment management codes (98979, 98980, 98981) — monitoring days alone are not sufficient
- **CPT thresholds**: ≥2 days → 98985, ≥16 days → 98977, ≥10 min + sync → 98979, ≥20 min + sync → 98980, each additional 20 min → 98981
- **Recovery score** is a demo algorithm (not clinical): exercise adherence 25 pts + pain improvement 25 pts + avg steps vs 5000/day target 25 pts + monitoring consistency vs 16 days 25 pts
- **Risk flags** trigger on: pain ≥7 for 3 consecutive days (high), pain spike ≥8 (medium), no exercises for 3 days (high), SpO₂ <94% (high), HR >105 bpm (medium), no check-in for 3+ days (medium)
- **`extra_metrics`** is a JSON blob on `CheckIn` storing all 35+ HealthKit metric keys; the trends endpoint dynamically discovers all keys across all check-ins and builds series for each — adding a new metric key in the iOS app automatically appears in the dashboard chart
- The demo seeds therapist ID=1 and patient IDs 1–3; seed data is inserted directly (bypassing the API), so MonitoringDay records are created manually in `seed.py`
- The dashboard hardcodes `therapist_id=1`; the iOS app hardcodes `patientId=1`
- CPT reimbursement figures in `billing.py` are approximate and marked for accuracy review

## Next.js Notes

The dashboard's `dashboard/AGENTS.md` notes this Next.js version may have breaking API changes from older training data. Read `node_modules/next/dist/docs/` before writing Next.js-specific code.
