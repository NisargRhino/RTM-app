import Foundation

struct APIClient {
    static let baseURL = "http://192.168.9.138:8000"

    // Submit a daily check-in with HealthKit data
    static func submitCheckIn(
        patientId: Int,
        painScore: Int,
        exercisesCompleted: Bool,
        symptoms: String?,
        healthData: HealthKitData,
        allMetrics: [String: Double] = [:]
    ) async throws {
        guard let url = URL(string: "\(baseURL)/checkins/") else { return }

        let today = ISO8601DateFormatter().string(from: Date()).prefix(10)
        var body: [String: Any] = [
            "patient_id": patientId,
            "checkin_date": String(today),
            "pain_score": painScore,
            "exercises_completed": exercisesCompleted,
        ]
        if let s = symptoms, !s.isEmpty { body["symptoms"] = s }
        if let v = healthData.steps            { body["steps"] = v }
        if let v = healthData.heartRateAvg     { body["heart_rate_avg"] = v }
        if let v = healthData.activeEnergyKcal { body["active_energy_kcal"] = v }
        if let v = healthData.exerciseMinutes  { body["exercise_minutes"] = v }
        if let v = healthData.distanceKm       { body["distance_km"] = v }
        if let v = healthData.sleepHours       { body["sleep_hours"] = v }
        if !allMetrics.isEmpty                 { body["extra_metrics"] = allMetrics }

        let data = try JSONSerialization.data(withJSONObject: body)

        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = data

        let (_, response) = try await URLSession.shared.data(for: request)
        guard let http = response as? HTTPURLResponse, (200...201).contains(http.statusCode) else {
            throw APIError.badResponse
        }
    }

    static func fetchBillingSummary(patientId: Int) async throws -> BillingSummary {
        guard let url = URL(string: "\(baseURL)/patients/\(patientId)/billing-summary") else {
            throw APIError.badURL
        }
        let (data, _) = try await URLSession.shared.data(from: url)
        return try JSONDecoder().decode(BillingSummary.self, from: data)
    }
}

struct BillingSummary: Codable {
    let monitoringDays: Int
    let monitoringDaysTarget: Int
    let clinicianMinutes: Int
    let estimatedReimbursement: String

    enum CodingKeys: String, CodingKey {
        case monitoringDays = "monitoring_days"
        case monitoringDaysTarget = "monitoring_days_target"
        case clinicianMinutes = "clinician_minutes"
        case estimatedReimbursement = "estimated_reimbursement"
    }
}

enum APIError: LocalizedError {
    case badURL, badResponse
    var errorDescription: String? {
        switch self {
        case .badURL: return "Invalid URL."
        case .badResponse: return "Server returned an error."
        }
    }
}
