from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
import models  # ensure all models are registered

from routes import patients, checkins, interactions, reports, therapists

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="RTM Platform API",
    description="Remote Therapeutic Monitoring platform for post-operative physiotherapy patients",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(therapists.router)
app.include_router(patients.router)
app.include_router(checkins.router)
app.include_router(interactions.router)
app.include_router(reports.router)


@app.get("/")
def root():
    return {
        "service": "RTM Platform API",
        "version": "0.1.0",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
