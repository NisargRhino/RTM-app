from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from datetime import date
from database import get_db
from models import Patient, Therapist, Interaction

router = APIRouter(prefix="/interactions", tags=["interactions"])


class InteractionCreate(BaseModel):
    patient_id: int
    therapist_id: int
    interaction_date: date
    interaction_type: str  # "phone" | "video"
    duration_minutes: int = Field(..., ge=1)
    notes: str | None = None


class InteractionOut(BaseModel):
    id: int
    patient_id: int
    therapist_id: int
    interaction_date: date
    interaction_type: str
    duration_minutes: int
    notes: str | None

    model_config = {"from_attributes": True}


@router.post("/", response_model=InteractionOut, status_code=201)
def log_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    if payload.interaction_type not in ("phone", "video"):
        raise HTTPException(status_code=422, detail="interaction_type must be 'phone' or 'video'")
    patient = db.query(Patient).filter(Patient.id == payload.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    therapist = db.query(Therapist).filter(Therapist.id == payload.therapist_id).first()
    if not therapist:
        raise HTTPException(status_code=404, detail="Therapist not found")
    interaction = Interaction(**payload.model_dump())
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


@router.get("/patient/{patient_id}", response_model=list[InteractionOut])
def get_patient_interactions(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return (
        db.query(Interaction)
        .filter(Interaction.patient_id == patient_id)
        .order_by(Interaction.interaction_date.desc())
        .all()
    )
