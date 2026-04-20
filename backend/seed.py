"""
Seed script — populates the database with realistic demo data.
Run: python seed.py
"""
import random
from datetime import date, timedelta
from database import SessionLocal, engine, Base
from models import Therapist, Patient, CheckIn, Interaction, MonitoringDay

Base.metadata.create_all(bind=engine)
db = SessionLocal()

# Clear existing data
for model in [MonitoringDay, Interaction, CheckIn, Patient, Therapist]:
    db.query(model).delete()
db.commit()

# --- Therapist ---
therapist = Therapist(
    name="Dr. Harman Brah",
    email="harmanbrah.com",
    clinic_name="Harman Brah Clinic",
)
db.add(therapist)
db.commit()
db.refresh(therapist)

# --- Patients ---
patients_data = [
    {
        "name": "James Wilson",
        "email": "james.wilson@email.com",
        "date_of_birth": date(1958, 4, 12),
        "surgery_date": date.today() - timedelta(days=28),
        "surgery_type": "Total Knee Replacement (Right)",
        "days_of_data": 20,
        "pain_trend": "improving",
    },
    {
        "name": "Maria Garcia",
        "email": "maria.garcia@email.com",
        "date_of_birth": date(1965, 9, 3),
        "surgery_date": date.today() - timedelta(days=18),
        "surgery_type": "Rotator Cuff Repair (Left Shoulder)",
        "days_of_data": 12,
        "pain_trend": "steady",
    },
    {
        "name": "Robert Kim",
        "email": "robert.kim@email.com",
        "date_of_birth": date(1952, 1, 22),
        "surgery_date": date.today() - timedelta(days=35),
        "surgery_type": "Total Hip Replacement",
        "days_of_data": 25,
        "pain_trend": "improving",
    },
]

for pd in patients_data:
    days_of_data = pd.pop("days_of_data")
    pain_trend = pd.pop("pain_trend")

    patient = Patient(**pd, therapist_id=therapist.id, consent_given=True)
    db.add(patient)
    db.commit()
    db.refresh(patient)

    # Generate check-ins
    base_pain = 7 if pain_trend == "improving" else 5
    for i in range(days_of_data):
        checkin_date = date.today() - timedelta(days=days_of_data - i)
        pain = max(0, base_pain - (i * 0.2 if pain_trend == "improving" else 0) + random.uniform(-0.5, 0.5))
        steps_base = 1500 + i * 120  # gradually increasing steps
        checkin = CheckIn(
            patient_id=patient.id,
            checkin_date=checkin_date,
            pain_score=round(min(10, max(0, pain))),
            exercises_completed=random.random() > 0.15,
            symptoms=random.choice([None, None, None, "Some stiffness in the morning", "Mild swelling after PT"]),
            steps=steps_base + random.randint(-200, 300),
            heart_rate_avg=round(65 + random.uniform(-5, 10), 1),
            active_energy_kcal=round(180 + i * 8 + random.uniform(-20, 20), 1),
            exercise_minutes=random.randint(20, 45),
            distance_km=round((steps_base / 1312), 2),
            sleep_hours=round(random.uniform(5.5, 8.0), 1),
        )
        db.add(checkin)

        md = MonitoringDay(patient_id=patient.id, day=checkin_date)
        db.add(md)

    # Log 1–2 interactions
    interaction = Interaction(
        patient_id=patient.id,
        therapist_id=therapist.id,
        interaction_date=date.today() - timedelta(days=10),
        interaction_type="video",
        duration_minutes=22,
        notes="Patient progressing well. Reviewed home exercise program. Adjusted resistance band tension. No red flags.",
    )
    db.add(interaction)

    db.commit()

print("✓ Demo database seeded successfully")
print(f"  Therapist: {therapist.name} (ID {therapist.id})")
for p in db.query(Patient).all():
    md_count = db.query(MonitoringDay).filter(MonitoringDay.patient_id == p.id).count()
    print(f"  Patient: {p.name} (ID {p.id}) — {md_count} monitoring days")

db.close()
