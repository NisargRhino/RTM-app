import SwiftUI

@main
struct RTMPatientApp: App {
    // In a real app this comes from login/auth.
    // For demo, we hardcode patient ID 1 (James Wilson from seed data).
    let patientId = 1

    var body: some Scene {
        WindowGroup {
            CheckInView(patientId: patientId)
        }
    }
}
