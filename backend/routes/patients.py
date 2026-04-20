from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import date
from database import get_db
from models import Patient, Therapist
from services.billing import get_billing_summary

router = APIRouter(prefix="/patients", tags=["patients"])


class PatientCreate(BaseModel):
    name: str
    email: str
    date_of_birth: date
    surgery_date: date
    surgery_type: str
    therapist_id: int
    consent_given: bool = True


class PatientOut(BaseModel):
    id: int
    name: str
    email: str
    date_of_birth: date
    surgery_date: date
    surgery_type: str
    therapist_id: int
    consent_given: bool

    model_config = {"from_attributes": True}


@router.post("/", response_model=PatientOut, status_code=201)
def create_patient(payload: PatientCreate, db: Session = Depends(get_db)):
    therapist = db.query(Therapist).filter(Therapist.id == payload.therapist_id).first()
    if not therapist:
        raise HTTPException(status_code=404, detail="Therapist not found")
    existing = db.query(Patient).filter(Patient.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Patient email already registered")
    patient = Patient(**payload.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


@router.get("/", response_model=list[PatientOut])
def list_patients(therapist_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(Patient)
    if therapist_id:
        query = query.filter(Patient.therapist_id == therapist_id)
    return query.all()


@router.get("/{patient_id}", response_model=PatientOut)
def get_patient(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.get("/{patient_id}/billing-summary")
def billing_summary(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return get_billing_summary(db, patient_id)


@router.get("/{patient_id}/overview")
def patient_overview(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    checkins = patient.checkins
    billing = get_billing_summary(db, patient_id)

    avg_pain = round(sum(c.pain_score for c in checkins) / len(checkins), 1) if checkins else None
    adherence = round(sum(1 for c in checkins if c.exercises_completed) / len(checkins) * 100) if checkins else 0
    latest_steps = checkins[-1].steps if checkins and checkins[-1].steps else None

    return {
        "patient": {
            "id": patient.id,
            "name": patient.name,
            "surgery_type": patient.surgery_type,
            "surgery_date": patient.surgery_date.isoformat(),
            "days_since_surgery": (date.today() - patient.surgery_date).days,
        },
        "stats": {
            "total_checkins": len(checkins),
            "avg_pain_score": avg_pain,
            "exercise_adherence_pct": adherence,
            "latest_steps": latest_steps,
        },
        "billing": billing,
    }
