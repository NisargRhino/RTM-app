from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from datetime import date
from database import get_db
from models import Patient, CheckIn, MonitoringDay

router = APIRouter(prefix="/checkins", tags=["checkins"])


class CheckInCreate(BaseModel):
    patient_id: int
    checkin_date: date
    pain_score: int = Field(..., ge=0, le=10)
    exercises_completed: bool
    symptoms: str | None = None
    # Core HealthKit fields
    steps: int | None = None
    heart_rate_avg: float | None = None
    active_energy_kcal: float | None = None
    exercise_minutes: int | None = None
    distance_km: float | None = None
    sleep_hours: float | None = None
    # All extended HealthKit metrics (35+ types)
    extra_metrics: dict | None = None


class CheckInOut(BaseModel):
    id: int
    patient_id: int
    checkin_date: date
    pain_score: int
    exercises_completed: bool
    symptoms: str | None
    steps: int | None
    heart_rate_avg: float | None
    active_energy_kcal: float | None
    exercise_minutes: int | None
    distance_km: float | None
    sleep_hours: float | None
    extra_metrics: dict | None

    model_config = {"from_attributes": True}


@router.post("/", response_model=CheckInOut, status_code=201)
def submit_checkin(payload: CheckInCreate, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == payload.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    if not patient.consent_given:
        raise HTTPException(status_code=403, detail="Patient has not given consent for monitoring")

    # Upsert: one check-in per patient per day
    existing = db.query(CheckIn).filter(
        CheckIn.patient_id == payload.patient_id,
        CheckIn.checkin_date == payload.checkin_date,
    ).first()

    if existing:
        for field, value in payload.model_dump(exclude={"patient_id", "checkin_date"}).items():
            setattr(existing, field, value)
        db.commit()
        db.refresh(existing)
        checkin = existing
    else:
        checkin = CheckIn(**payload.model_dump())
        db.add(checkin)
        db.commit()
        db.refresh(checkin)

    # Record this as a monitoring day (upsert)
    md_exists = db.query(MonitoringDay).filter(
        MonitoringDay.patient_id == payload.patient_id,
        MonitoringDay.day == payload.checkin_date,
    ).first()
    if not md_exists:
        db.add(MonitoringDay(patient_id=payload.patient_id, day=payload.checkin_date))
        db.commit()

    return checkin


@router.get("/patient/{patient_id}", response_model=list[CheckInOut])
def get_patient_checkins(patient_id: int, limit: int = 30, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return (
        db.query(CheckIn)
        .filter(CheckIn.patient_id == patient_id)
        .order_by(CheckIn.checkin_date.desc())
        .limit(limit)
        .all()
    )


@router.get("/patient/{patient_id}/trends")
def get_trends(patient_id: int, db: Session = Depends(get_db)):
    checkins = (
        db.query(CheckIn)
        .filter(CheckIn.patient_id == patient_id)
        .order_by(CheckIn.checkin_date.asc())
        .all()
    )

    # Collect every key that appears in any extra_metrics blob
    extra_keys: set[str] = set()
    for c in checkins:
        if c.extra_metrics:
            extra_keys.update(c.extra_metrics.keys())

    # Build unified series dict — core columns + every extra_metric key
    series: dict = {
        "pain":               [c.pain_score          for c in checkins],
        "steps":              [c.steps               for c in checkins],
        "heart_rate":         [c.heart_rate_avg      for c in checkins],
        "active_energy_kcal": [c.active_energy_kcal  for c in checkins],
        "exercise_minutes":   [c.exercise_minutes    for c in checkins],
        "distance_km":        [c.distance_km         for c in checkins],
        "sleep_hours":        [c.sleep_hours         for c in checkins],
    }
    for key in extra_keys:
        series[key] = [
            (c.extra_metrics.get(key) if c.extra_metrics else None)
            for c in checkins
        ]

    return {
        "dates":             [c.checkin_date.isoformat() for c in checkins],
        "series":            series,
        "exercise_adherence":[c.exercises_completed for c in checkins],
        # backward-compat keys
        "pain_scores":       series["pain"],
        "heart_rate":        series["heart_rate"],
    }
