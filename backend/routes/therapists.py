from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from models import Therapist

router = APIRouter(prefix="/therapists", tags=["therapists"])


class TherapistCreate(BaseModel):
    name: str
    email: str
    clinic_name: str


class TherapistOut(BaseModel):
    id: int
    name: str
    email: str
    clinic_name: str

    model_config = {"from_attributes": True}


@router.post("/", response_model=TherapistOut, status_code=201)
def create_therapist(payload: TherapistCreate, db: Session = Depends(get_db)):
    existing = db.query(Therapist).filter(Therapist.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")
    therapist = Therapist(**payload.model_dump())
    db.add(therapist)
    db.commit()
    db.refresh(therapist)
    return therapist


@router.get("/", response_model=list[TherapistOut])
def list_therapists(db: Session = Depends(get_db)):
    return db.query(Therapist).all()


@router.get("/{therapist_id}", response_model=TherapistOut)
def get_therapist(therapist_id: int, db: Session = Depends(get_db)):
    therapist = db.query(Therapist).filter(Therapist.id == therapist_id).first()
    if not therapist:
        raise HTTPException(status_code=404, detail="Therapist not found")
    return therapist
