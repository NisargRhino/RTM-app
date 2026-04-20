from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from datetime import date
from database import get_db
from models import Patient, Therapist, CheckIn, Interaction
from services.billing import get_billing_summary
from services.pdf_generator import generate_rtm_report

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/{patient_id}/pdf")
def generate_report(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    therapist = db.query(Therapist).filter(Therapist.id == patient.therapist_id).first()
    billing = get_billing_summary(db, patient_id)

    today = date.today()
    period_start = date(today.year, today.month, 1)

    checkins = (
        db.query(CheckIn)
        .filter(CheckIn.patient_id == patient_id, CheckIn.checkin_date >= period_start)
        .order_by(CheckIn.checkin_date.asc())
        .all()
    )
    interactions = (
        db.query(Interaction)
        .filter(Interaction.patient_id == patient_id, Interaction.interaction_date >= period_start)
        .order_by(Interaction.interaction_date.asc())
        .all()
    )

    patient_dict = {
        "name": patient.name,
        "date_of_birth": patient.date_of_birth.isoformat(),
        "surgery_type": patient.surgery_type,
        "surgery_date": patient.surgery_date.isoformat(),
    }
    therapist_dict = {
        "name": therapist.name,
        "clinic_name": therapist.clinic_name,
        "email": therapist.email,
    }
    checkins_list = [
        {
            "checkin_date": c.checkin_date.isoformat(),
            "pain_score": c.pain_score,
            "exercises_completed": c.exercises_completed,
            "symptoms": c.symptoms,
            "steps": c.steps,
            "heart_rate_avg": c.heart_rate_avg,
        }
        for c in checkins
    ]
    interactions_list = [
        {
            "interaction_date": i.interaction_date.isoformat(),
            "interaction_type": i.interaction_type,
            "duration_minutes": i.duration_minutes,
            "notes": i.notes,
        }
        for i in interactions
    ]

    pdf_bytes = generate_rtm_report(patient_dict, therapist_dict, billing, checkins_list, interactions_list)

    filename = f"RTM_Report_{patient.name.replace(' ', '_')}_{today.isoformat()}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
