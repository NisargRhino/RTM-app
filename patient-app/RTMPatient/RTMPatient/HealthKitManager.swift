import Foundation
import HealthKit

// MARK: - Metric Category

enum MetricCategory: String, CaseIterable {
    case mobility      = "Mobility & Gait"
    case cardiovascular = "Cardiovascular"
    case activity      = "Activity & Energy"
    case body          = "Body Metrics"
    case sleep         = "Sleep & Recovery"
    case vitals        = "Vitals"

    var icon: String {
        switch self {
        case .mobility:       return "figure.walk"
        case .cardiovascular: return "heart.fill"
        case .activity:       return "flame.fill"
        case .body:           return "person.fill"
        case .sleep:          return "moon.fill"
        case .vitals:         return "waveform.path.ecg"
        }
    }

    var color: String { // SwiftUI color name
        switch self {
        case .mobility:       return "blue"
        case .cardiovascular: return "pink"
        case .activity:       return "orange"
        case .body:           return "purple"
        case .sleep:          return "indigo"
        case .vitals:         return "green"
        }
    }
}

// MARK: - Health Metric Definition

struct HealthMetricDefinition {
    let key: String                        // used as dict key sent to backend
    let name: String
    let category: MetricCategory
    let icon: String
    let unitLabel: String
    let fetchType: FetchType

    enum FetchType {
        case cumulativeSum(HKQuantityTypeIdentifier, HKUnit)
        case discreteAverage(HKQuantityTypeIdentifier, HKUnit)
        case discreteMost(HKQuantityTypeIdentifier, HKUnit)   // most recent
        case sleep
    }
}

// MARK: - All Physio-Relevant Metrics

let allPhysioMetrics: [HealthMetricDefinition] = [

    // ── Mobility & Gait ──────────────────────────────────────────────────────
    HealthMetricDefinition(key: "steps",              name: "Step Count",              category: .mobility,       icon: "figure.walk",         unitLabel: "steps",  fetchType: .cumulativeSum(.stepCount, .count())),
    HealthMetricDefinition(key: "distance_km",        name: "Walking + Running",       category: .mobility,       icon: "arrow.forward",        unitLabel: "km",     fetchType: .cumulativeSum(.distanceWalkingRunning, .meter())),
    HealthMetricDefinition(key: "flights_climbed",    name: "Flights Climbed",         category: .mobility,       icon: "staircase",            unitLabel: "floors", fetchType: .cumulativeSum(.flightsClimbed, .count())),
    HealthMetricDefinition(key: "walking_speed",      name: "Walking Speed",           category: .mobility,       icon: "speedometer",          unitLabel: "km/h",   fetchType: .discreteAverage(.walkingSpeed, HKUnit(from: "m/s"))),
    HealthMetricDefinition(key: "step_length",        name: "Step Length",             category: .mobility,       icon: "ruler",                unitLabel: "cm",     fetchType: .discreteAverage(.walkingStepLength, .meter())),
    HealthMetricDefinition(key: "walk_asymmetry",     name: "Walking Asymmetry",       category: .mobility,       icon: "arrow.left.arrow.right",unitLabel: "%",     fetchType: .discreteAverage(.walkingAsymmetryPercentage, .percent())),
    HealthMetricDefinition(key: "double_support",     name: "Double Support Time",     category: .mobility,       icon: "figure.stand",         unitLabel: "%",      fetchType: .discreteAverage(.walkingDoubleSupportPercentage, .percent())),
    HealthMetricDefinition(key: "stair_ascent_speed", name: "Stair Ascent Speed",      category: .mobility,       icon: "arrow.up",             unitLabel: "floors/s",fetchType: .discreteAverage(.stairAscentSpeed, HKUnit(from: "m/s"))),
    HealthMetricDefinition(key: "stair_descent_speed",name: "Stair Descent Speed",     category: .mobility,       icon: "arrow.down",           unitLabel: "floors/s",fetchType: .discreteAverage(.stairDescentSpeed, HKUnit(from: "m/s"))),
    HealthMetricDefinition(key: "walking_steadiness", name: "Walking Steadiness",      category: .mobility,       icon: "figure.walk.motion",   unitLabel: "%",      fetchType: .discreteMost(.appleWalkingSteadiness, .percent())),
    HealthMetricDefinition(key: "six_min_walk",       name: "6-Min Walk Distance",     category: .mobility,       icon: "figure.walk.arrival",  unitLabel: "m",      fetchType: .discreteMost(.sixMinuteWalkTestDistance, .meter())),
    HealthMetricDefinition(key: "distance_cycling",   name: "Cycling Distance",        category: .mobility,       icon: "bicycle",              unitLabel: "km",     fetchType: .cumulativeSum(.distanceCycling, .meter())),

    // ── Cardiovascular ───────────────────────────────────────────────────────
    HealthMetricDefinition(key: "heart_rate_avg",     name: "Heart Rate (Avg)",        category: .cardiovascular, icon: "heart.fill",           unitLabel: "bpm",    fetchType: .discreteAverage(.heartRate, HKUnit(from: "count/min"))),
    HealthMetricDefinition(key: "resting_heart_rate", name: "Resting Heart Rate",      category: .cardiovascular, icon: "heart",                unitLabel: "bpm",    fetchType: .discreteMost(.restingHeartRate, HKUnit(from: "count/min"))),
    HealthMetricDefinition(key: "hrv",                name: "Heart Rate Variability",  category: .cardiovascular, icon: "waveform.path.ecg",    unitLabel: "ms",     fetchType: .discreteAverage(.heartRateVariabilitySDNN, .secondUnit(with: .milli))),
    HealthMetricDefinition(key: "vo2_max",            name: "VO₂ Max",                 category: .cardiovascular, icon: "lungs.fill",           unitLabel: "mL/kg/min",fetchType: .discreteMost(.vo2Max, HKUnit(from: "ml/kg·min"))),
    HealthMetricDefinition(key: "oxygen_saturation",  name: "Blood Oxygen (SpO₂)",     category: .cardiovascular, icon: "drop.fill",            unitLabel: "%",      fetchType: .discreteAverage(.oxygenSaturation, .percent())),
    HealthMetricDefinition(key: "respiratory_rate",   name: "Respiratory Rate",        category: .cardiovascular, icon: "wind",                 unitLabel: "br/min", fetchType: .discreteAverage(.respiratoryRate, HKUnit(from: "count/min"))),

    // ── Activity & Energy ────────────────────────────────────────────────────
    HealthMetricDefinition(key: "active_energy_kcal", name: "Active Energy",           category: .activity,       icon: "flame.fill",           unitLabel: "kcal",   fetchType: .cumulativeSum(.activeEnergyBurned, .kilocalorie())),
    HealthMetricDefinition(key: "basal_energy_kcal",  name: "Resting Energy",          category: .activity,       icon: "flame",                unitLabel: "kcal",   fetchType: .cumulativeSum(.basalEnergyBurned, .kilocalorie())),
    HealthMetricDefinition(key: "exercise_minutes",   name: "Exercise Time",           category: .activity,       icon: "stopwatch.fill",       unitLabel: "min",    fetchType: .cumulativeSum(.appleExerciseTime, .minute())),
    HealthMetricDefinition(key: "stand_time",         name: "Stand Time",              category: .activity,       icon: "figure.stand",         unitLabel: "min",    fetchType: .cumulativeSum(.appleStandTime, .minute())),
    HealthMetricDefinition(key: "push_count",         name: "Push Count",              category: .activity,       icon: "hand.raised.fill",     unitLabel: "pushes", fetchType: .cumulativeSum(.pushCount, .count())),
    HealthMetricDefinition(key: "swim_strokes",       name: "Swimming Strokes",        category: .activity,       icon: "figure.pool.swim",     unitLabel: "strokes",fetchType: .cumulativeSum(.swimmingStrokeCount, .count())),
    HealthMetricDefinition(key: "swim_distance_m",    name: "Swimming Distance",       category: .activity,       icon: "figure.open.water.swim",unitLabel: "m",     fetchType: .cumulativeSum(.distanceSwimming, .meter())),

    // ── Body Metrics ─────────────────────────────────────────────────────────
    HealthMetricDefinition(key: "body_mass_kg",       name: "Body Weight",             category: .body,           icon: "scalemass.fill",       unitLabel: "kg",     fetchType: .discreteMost(.bodyMass, .gramUnit(with: .kilo))),
    HealthMetricDefinition(key: "bmi",                name: "BMI",                     category: .body,           icon: "person.fill.checkmark", unitLabel: "",      fetchType: .discreteMost(.bodyMassIndex, .count())),
    HealthMetricDefinition(key: "body_fat_pct",       name: "Body Fat",                category: .body,           icon: "percent",              unitLabel: "%",      fetchType: .discreteMost(.bodyFatPercentage, .percent())),
    HealthMetricDefinition(key: "lean_body_mass_kg",  name: "Lean Body Mass",          category: .body,           icon: "person.bust",          unitLabel: "kg",     fetchType: .discreteMost(.leanBodyMass, .gramUnit(with: .kilo))),
    HealthMetricDefinition(key: "waist_cm",           name: "Waist Circumference",     category: .body,           icon: "circle.dashed",        unitLabel: "cm",     fetchType: .discreteMost(.waistCircumference, .meter())),

    // ── Sleep & Recovery ─────────────────────────────────────────────────────
    HealthMetricDefinition(key: "sleep_hours",        name: "Sleep Duration",          category: .sleep,          icon: "moon.fill",            unitLabel: "hrs",    fetchType: .sleep),

    // ── Vitals ───────────────────────────────────────────────────────────────
    HealthMetricDefinition(key: "body_temp_c",        name: "Body Temperature",        category: .vitals,         icon: "thermometer.medium",   unitLabel: "°C",     fetchType: .discreteMost(.bodyTemperature, .degreeCelsius())),
    HealthMetricDefinition(key: "blood_glucose",      name: "Blood Glucose",           category: .vitals,         icon: "drop.degreesign.fill",  unitLabel: "mg/dL", fetchType: .discreteMost(.bloodGlucose, HKUnit(from: "mg/dL"))),
]

// MARK: - HealthKitManager

class HealthKitManager: ObservableObject {
    let store = HKHealthStore()

    var readTypes: Set<HKObjectType> {
        var types = Set<HKObjectType>()
        for metric in allPhysioMetrics {
            switch metric.fetchType {
            case .cumulativeSum(let id, _), .discreteAverage(let id, _), .discreteMost(let id, _):
                if let t = HKObjectType.quantityType(forIdentifier: id) { types.insert(t) }
            case .sleep:
                if let t = HKObjectType.categoryType(forIdentifier: .sleepAnalysis) { types.insert(t) }
            }
        }
        return types
    }

    func requestAuthorization() async throws {
        guard HKHealthStore.isHealthDataAvailable() else { throw HealthKitError.notAvailable }
        try await store.requestAuthorization(toShare: [], read: readTypes)
    }

    // MARK: Core fetch helpers

    private func dayRange(for date: Date) -> (Date, Date) {
        let cal = Calendar.current
        let start = cal.startOfDay(for: date)
        let end = cal.date(byAdding: .day, value: 1, to: start)!
        return (start, end)
    }

    func fetchCumulativeSum(type: HKQuantityTypeIdentifier, unit: HKUnit, for date: Date) async -> Double? {
        guard let qt = HKObjectType.quantityType(forIdentifier: type) else { return nil }
        let (start, end) = dayRange(for: date)
        let predicate = HKQuery.predicateForSamples(withStart: start, end: end)
        return await withCheckedContinuation { cont in
            let q = HKStatisticsQuery(quantityType: qt, quantitySamplePredicate: predicate, options: .cumulativeSum) { _, s, _ in
                cont.resume(returning: s?.sumQuantity()?.doubleValue(for: unit))
            }
            store.execute(q)
        }
    }

    func fetchDiscreteAverage(type: HKQuantityTypeIdentifier, unit: HKUnit, for date: Date) async -> Double? {
        guard let qt = HKObjectType.quantityType(forIdentifier: type) else { return nil }
        let (start, end) = dayRange(for: date)
        let predicate = HKQuery.predicateForSamples(withStart: start, end: end)
        return await withCheckedContinuation { cont in
            let q = HKStatisticsQuery(quantityType: qt, quantitySamplePredicate: predicate, options: .discreteAverage) { _, s, _ in
                cont.resume(returning: s?.averageQuantity()?.doubleValue(for: unit))
            }
            store.execute(q)
        }
    }

    func fetchMostRecent(type: HKQuantityTypeIdentifier, unit: HKUnit) async -> Double? {
        guard let qt = HKObjectType.quantityType(forIdentifier: type) else { return nil }
        return await withCheckedContinuation { cont in
            let sort = NSSortDescriptor(key: HKSampleSortIdentifierStartDate, ascending: false)
            let q = HKSampleQuery(sampleType: qt, predicate: nil, limit: 1, sortDescriptors: [sort]) { _, samples, _ in
                let val = (samples?.first as? HKQuantitySample)?.quantity.doubleValue(for: unit)
                cont.resume(returning: val)
            }
            store.execute(q)
        }
    }

    func fetchSleepHours(for date: Date) async -> Double? {
        guard let sleepType = HKObjectType.categoryType(forIdentifier: .sleepAnalysis) else { return nil }
        let cal = Calendar.current
        let start = cal.date(byAdding: .hour, value: -24, to: cal.startOfDay(for: date))!
        let end = cal.startOfDay(for: date)
        let predicate = HKQuery.predicateForSamples(withStart: start, end: end)
        return await withCheckedContinuation { cont in
            let q = HKSampleQuery(sampleType: sleepType, predicate: predicate, limit: HKObjectQueryNoLimit, sortDescriptors: nil) { _, samples, _ in
                guard let samples = samples as? [HKCategorySample] else { cont.resume(returning: nil); return }
                let asleep = samples.filter { $0.value == HKCategoryValueSleepAnalysis.asleepUnspecified.rawValue }
                let total = asleep.reduce(0.0) { $0 + $1.endDate.timeIntervalSince($1.startDate) }
                cont.resume(returning: total > 0 ? total / 3600 : nil)
            }
            store.execute(q)
        }
    }

    // MARK: Collect all metrics

    /// Returns a dict of [metricKey: value] for all metrics that returned data.
    func collectAllMetrics() async -> [String: Double] {
        let today = Date()
        var results: [String: Double] = [:]

        await withTaskGroup(of: (String, Double?).self) { group in
            for metric in allPhysioMetrics {
                group.addTask {
                    var value: Double? = nil
                    switch metric.fetchType {
                    case .cumulativeSum(let id, let unit):
                        value = await self.fetchCumulativeSum(type: id, unit: unit, for: today)
                        // Convert meters → km for distance fields
                        if (id == .distanceWalkingRunning || id == .distanceCycling), let v = value {
                            value = v / 1000
                        }
                        // Convert meters → cm for waist, step length
                        if id == .waistCircumference, let v = value { value = v * 100 }
                    case .discreteAverage(let id, let unit):
                        value = await self.fetchDiscreteAverage(type: id, unit: unit, for: today)
                        if id == .walkingSpeed, let v = value { value = v * 3.6 }      // m/s → km/h
                        if id == .walkingStepLength, let v = value { value = v * 100 } // m → cm
                        if id == .walkingAsymmetryPercentage, let v = value { value = v * 100 }
                        if id == .walkingDoubleSupportPercentage, let v = value { value = v * 100 }
                        if id == .heartRateVariabilitySDNN, let v = value { value = v * 1000 } // s → ms
                        if id == .oxygenSaturation, let v = value { value = v * 100 }
                        if id == .respiratoryRate {}
                    case .discreteMost(let id, let unit):
                        value = await self.fetchMostRecent(type: id, unit: unit)
                        if id == .bodyFatPercentage, let v = value { value = v * 100 }
                        if id == .appleWalkingSteadiness, let v = value { value = v * 100 }
                        if id == .waistCircumference, let v = value { value = v * 100 }
                    case .sleep:
                        value = await self.fetchSleepHours(for: today)
                    }
                    return (metric.key, value)
                }
            }
            for await (key, value) in group {
                if let v = value { results[key] = v }
            }
        }
        return results
    }

    // MARK: Core fields (for backward compat with API)
    func collectCoreData(from all: [String: Double]) -> HealthKitData {
        HealthKitData(
            steps:             all["steps"].map { Int($0) },
            heartRateAvg:      all["heart_rate_avg"],
            activeEnergyKcal:  all["active_energy_kcal"],
            exerciseMinutes:   all["exercise_minutes"].map { Int($0) },
            distanceKm:        all["distance_km"],
            sleepHours:        all["sleep_hours"]
        )
    }
}

// MARK: - Supporting types

struct HealthKitData {
    var steps: Int?
    var heartRateAvg: Double?
    var activeEnergyKcal: Double?
    var exerciseMinutes: Int?
    var distanceKm: Double?
    var sleepHours: Double?
}

enum HealthKitError: LocalizedError {
    case notAvailable
    var errorDescription: String? { "HealthKit is not available on this device." }
}
