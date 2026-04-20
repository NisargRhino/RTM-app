from sqlalchemy import Column, Integer, String, Float, Boolean, Date, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class Therapist(Base):
    __tablename__ = "therapists"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    clinic_name = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    patients = relationship("Patient", back_populates="therapist")
    interactions = relationship("Interaction", back_populates="therapist")


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    date_of_birth = Column(Date, nullable=False)
    surgery_date = Column(Date, nullable=False)
    surgery_type = Column(String, nullable=False)  # e.g. "Total Knee Replacement"
    therapist_id = Column(Integer, ForeignKey("therapists.id"), nullable=False)
    consent_given = Column(Boolean, default=False)
    enrolled_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    therapist = relationship("Therapist", back_populates="patients")
    checkins = relationship("CheckIn", back_populates="patient")
    interactions = relationship("Interaction", back_populates="patient")
    monitoring_days = relationship("MonitoringDay", back_populates="patient")


class CheckIn(Base):
    __tablename__ = "checkins"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    checkin_date = Column(Date, nullable=False)

    # Patient-reported outcomes
    pain_score = Column(Integer, nullable=False)          # 0–10
    exercises_completed = Column(Boolean, nullable=False)
    symptoms = Column(Text, nullable=True)                # free text

    # HealthKit data (auto-collected)
    steps = Column(Integer, nullable=True)
    heart_rate_avg = Column(Float, nullable=True)         # bpm
    active_energy_kcal = Column(Float, nullable=True)
    exercise_minutes = Column(Integer, nullable=True)
    distance_km = Column(Float, nullable=True)
    sleep_hours = Column(Float, nullable=True)

    # All additional HealthKit metrics (35+ physio-relevant types)
    extra_metrics = Column(JSON, nullable=True)

    submitted_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    patient = relationship("Patient", back_populates="checkins")


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    therapist_id = Column(Integer, ForeignKey("therapists.id"), nullable=False)
    interaction_date = Column(Date, nullable=False)
    interaction_type = Column(String, nullable=False)     # "phone" | "video"
    duration_minutes = Column(Integer, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    patient = relationship("Patient", back_populates="interactions")
    therapist = relationship("Therapist", back_populates="interactions")


class MonitoringDay(Base):
    __tablename__ = "monitoring_days"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    day = Column(Date, nullable=False)

    patient = relationship("Patient", back_populates="monitoring_days")
