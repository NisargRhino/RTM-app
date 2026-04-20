import SwiftUI

struct CheckInView: View {
    let patientId: Int
    @StateObject private var hkManager = HealthKitManager()

    @State private var painScore: Double = 5
    @State private var exercisesDone = false
    @State private var symptoms = ""
    @State private var allMetrics: [String: Double] = [:]
    @State private var isLoading = false
    @State private var submitted = false
    @State private var error: String? = nil
    @State private var billingSummary: BillingSummary? = nil
    @State private var showAllMetrics = false

    var healthData: HealthKitData { hkManager.collectCoreData(from: allMetrics) }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 20) {

                    // ── HealthKit Summary Card ──────────────────────────────
                    HealthKitSummaryCard(
                        allMetrics: allMetrics,
                        isLoading: isLoading,
                        onViewAll: { showAllMetrics = true }
                    )

                    // ── Pain ───────────────────────────────────────────────
                    VStack(alignment: .leading, spacing: 8) {
                        Label("Pain Level", systemImage: "thermometer.medium")
                            .font(.headline)
                        HStack {
                            Text("0").foregroundStyle(.green).font(.caption)
                            Slider(value: $painScore, in: 0...10, step: 1)
                                .tint(painColor(for: Int(painScore)))
                            Text("10").foregroundStyle(.red).font(.caption)
                        }
                        HStack {
                            Spacer()
                            Text("\(Int(painScore)) / 10")
                                .font(.title2.bold())
                                .foregroundStyle(painColor(for: Int(painScore)))
                            Spacer()
                        }
                    }
                    .padding()
                    .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 16))

                    // ── Exercises ──────────────────────────────────────────
                    VStack(alignment: .leading, spacing: 8) {
                        Label("Exercise Completion", systemImage: "figure.walk")
                            .font(.headline)
                        Toggle("Completed today's exercises", isOn: $exercisesDone)
                            .toggleStyle(.switch).tint(.blue)
                    }
                    .padding()
                    .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 16))

                    // ── Symptoms ───────────────────────────────────────────
                    VStack(alignment: .leading, spacing: 8) {
                        Label("Symptoms / Notes", systemImage: "note.text")
                            .font(.headline)
                        TextField("Any pain, swelling, or concerns?", text: $symptoms, axis: .vertical)
                            .lineLimit(3...5)
                            .padding(10)
                            .background(Color(.secondarySystemBackground))
                            .clipShape(RoundedRectangle(cornerRadius: 10))
                    }
                    .padding()
                    .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 16))

                    // ── Billing ────────────────────────────────────────────
                    if let billing = billingSummary {
                        BillingProgressCard(billing: billing)
                    }

                    // ── Submit ─────────────────────────────────────────────
                    if submitted {
                        Label("Check-in submitted! Keep it up.", systemImage: "checkmark.circle.fill")
                            .foregroundStyle(.green)
                            .font(.subheadline.weight(.medium))
                            .frame(maxWidth: .infinity)
                            .padding()
                            .background(Color.green.opacity(0.1), in: RoundedRectangle(cornerRadius: 12))
                    } else {
                        Button(action: submit) {
                            if isLoading {
                                ProgressView().tint(.white)
                            } else {
                                Label("Submit Today's Check-in", systemImage: "paperplane.fill")
                            }
                        }
                        .frame(maxWidth: .infinity)
                        .padding()
                        .background(Color.blue)
                        .foregroundStyle(.white)
                        .font(.headline)
                        .clipShape(RoundedRectangle(cornerRadius: 14))
                        .disabled(isLoading)
                    }

                    if let error {
                        Text(error).foregroundStyle(.red).font(.caption).multilineTextAlignment(.center)
                    }
                }
                .padding()
            }
            .navigationTitle("Daily Check-in")
            .sheet(isPresented: $showAllMetrics) {
                AllMetricsView(allMetrics: allMetrics)
            }
            .task { await loadData() }
        }
    }

    private func loadData() async {
        isLoading = true
        do {
            try await hkManager.requestAuthorization()
            async let metrics = hkManager.collectAllMetrics()
            async let billing = APIClient.fetchBillingSummary(patientId: patientId)
            allMetrics = await metrics
            billingSummary = try await billing
        } catch {
            self.error = error.localizedDescription
        }
        isLoading = false
    }

    private func submit() {
        Task {
            isLoading = true
            error = nil
            do {
                try await APIClient.submitCheckIn(
                    patientId: patientId,
                    painScore: Int(painScore),
                    exercisesCompleted: exercisesDone,
                    symptoms: symptoms.isEmpty ? nil : symptoms,
                    healthData: healthData,
                    allMetrics: allMetrics
                )
                submitted = true
                billingSummary = try await APIClient.fetchBillingSummary(patientId: patientId)
            } catch {
                self.error = error.localizedDescription
            }
            isLoading = false
        }
    }

    private func painColor(for score: Int) -> Color {
        score <= 3 ? .green : score <= 6 ? .orange : .red
    }
}

// MARK: - HealthKit Summary Card (shows highlights + "View all" button)

struct HealthKitSummaryCard: View {
    let allMetrics: [String: Double]
    let isLoading: Bool
    let onViewAll: () -> Void

    private let highlights: [(key: String, icon: String, label: String, format: (Double) -> String, color: Color)] = [
        ("steps",            "figure.walk",  "Steps",       { "\(Int($0))" },                      .blue),
        ("heart_rate_avg",   "heart.fill",   "Heart Rate",  { "\(Int($0)) bpm" },                  .pink),
        ("active_energy_kcal","flame.fill",  "Active Cal",  { "\(Int($0)) kcal" },                 .orange),
        ("sleep_hours",      "moon.fill",    "Sleep",       { String(format: "%.1f hr", $0) },      .indigo),
        ("walking_speed",    "speedometer",  "Walk Speed",  { String(format: "%.1f km/h", $0) },   .blue),
        ("oxygen_saturation","drop.fill",    "SpO₂",        { String(format: "%.0f%%", $0) },       .cyan),
    ]

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                Label("Apple Health", systemImage: "heart.fill")
                    .font(.headline).foregroundStyle(.pink)
                Spacer()
                Button(action: onViewAll) {
                    Text("View all \(allPhysioMetrics.count)")
                        .font(.caption.bold())
                        .foregroundStyle(.blue)
                }
            }

            if isLoading {
                ProgressView("Reading HealthKit…").frame(maxWidth: .infinity)
            } else {
                LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible()), GridItem(.flexible())], spacing: 10) {
                    ForEach(highlights, id: \.key) { h in
                        MetricTile(
                            icon: h.icon,
                            value: allMetrics[h.key].map { h.format($0) } ?? "—",
                            label: h.label,
                            color: h.color
                        )
                    }
                }
            }
        }
        .padding()
        .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 16))
    }
}

// MARK: - All Metrics Sheet (searchable, categorised)

struct AllMetricsView: View {
    let allMetrics: [String: Double]
    @State private var search = ""
    @Environment(\.dismiss) private var dismiss

    var filteredMetrics: [HealthMetricDefinition] {
        if search.isEmpty { return allPhysioMetrics }
        let q = search.lowercased()
        return allPhysioMetrics.filter {
            $0.name.lowercased().contains(q) ||
            $0.category.rawValue.lowercased().contains(q) ||
            $0.key.lowercased().contains(q)
        }
    }

    var groupedMetrics: [(MetricCategory, [HealthMetricDefinition])] {
        let grouped = Dictionary(grouping: filteredMetrics, by: \.category)
        return MetricCategory.allCases.compactMap { cat in
            guard let items = grouped[cat], !items.isEmpty else { return nil }
            return (cat, items)
        }
    }

    var body: some View {
        NavigationStack {
            List {
                ForEach(groupedMetrics, id: \.0) { category, metrics in
                    Section {
                        ForEach(metrics, id: \.key) { metric in
                            MetricRow(metric: metric, value: allMetrics[metric.key])
                        }
                    } header: {
                        Label(category.rawValue, systemImage: category.icon)
                            .font(.subheadline.bold())
                            .textCase(nil)
                    }
                }

                if groupedMetrics.isEmpty {
                    ContentUnavailableView.search(text: search)
                }
            }
            .listStyle(.insetGrouped)
            .searchable(text: $search, prompt: "Search metrics…")
            .navigationTitle("All Health Metrics")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                }
            }
        }
    }
}

struct MetricRow: View {
    let metric: HealthMetricDefinition
    let value: Double?

    var formattedValue: String {
        guard let v = value else { return "No data" }
        // Round to sensible decimals
        if metric.unitLabel == "steps" || metric.unitLabel == "kcal" ||
           metric.unitLabel == "min" || metric.unitLabel == "floors" ||
           metric.unitLabel == "pushes" || metric.unitLabel == "strokes" {
            return "\(Int(v)) \(metric.unitLabel)"
        }
        return String(format: "%.1f", v) + (metric.unitLabel.isEmpty ? "" : " \(metric.unitLabel)")
    }

    var categoryColor: Color {
        switch metric.category {
        case .mobility:       return .blue
        case .cardiovascular: return .pink
        case .activity:       return .orange
        case .body:           return .purple
        case .sleep:          return .indigo
        case .vitals:         return .green
        }
    }

    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: metric.icon)
                .foregroundStyle(categoryColor)
                .frame(width: 24)
            VStack(alignment: .leading, spacing: 2) {
                Text(metric.name).font(.subheadline)
                Text(metric.category.rawValue).font(.caption).foregroundStyle(.secondary)
            }
            Spacer()
            Text(formattedValue)
                .font(.subheadline.bold())
                .foregroundStyle(value != nil ? .primary : .tertiary)
        }
    }
}

// MARK: - Reusable tile

struct MetricTile: View {
    let icon: String
    let value: String
    let label: String
    var color: Color = .blue

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Image(systemName: icon).foregroundStyle(color).font(.caption)
            Text(value).font(.subheadline.bold()).lineLimit(1).minimumScaleFactor(0.7)
            Text(label).font(.caption2).foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(10)
        .background(color.opacity(0.08), in: RoundedRectangle(cornerRadius: 10))
    }
}

// MARK: - Billing Progress Card

struct BillingProgressCard: View {
    let billing: BillingSummary

    var progress: Double { min(1.0, Double(billing.monitoringDays) / Double(billing.monitoringDaysTarget)) }

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Label("RTM Monitoring Progress", systemImage: "chart.bar.fill")
                .font(.headline).foregroundStyle(.blue)
            Text("Your data is being recorded to support Medicare billing.")
                .font(.caption).foregroundStyle(.secondary)
            ProgressView(value: progress).tint(progress >= 1 ? .green : .blue)
            HStack {
                Text("\(billing.monitoringDays) / \(billing.monitoringDaysTarget) days").font(.caption.bold())
                Spacer()
                Text(billing.estimatedReimbursement + " eligible").font(.caption.bold()).foregroundStyle(.blue)
            }
        }
        .padding()
        .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 16))
    }
}
