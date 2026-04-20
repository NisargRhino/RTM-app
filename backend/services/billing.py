"""
RTM CPT billing eligibility logic.
Medicare RTM codes: 98975, 98977, 98979, 98980, 98981, 98985

NOTE: Reimbursement figures and thresholds are practice/estimate values only.
Verify against current CMS fee schedule before live billing.
"""
from datetime import date
from sqlalchemy.orm import Session
from models import MonitoringDay, Interaction, CheckIn


# ── Helpers ───────────────────────────────────────────────────────────────────

def get_period_start(reference_date: date) -> date:
    return reference_date.replace(day=1)


def get_monitoring_days_count(db: Session, patient_id: int, period_start: date, period_end: date) -> int:
    return db.query(MonitoringDay).filter(
        MonitoringDay.patient_id == patient_id,
        MonitoringDay.day >= period_start,
        MonitoringDay.day <= period_end,
    ).count()


def get_clinician_minutes(db: Session, patient_id: int, period_start: date, period_end: date) -> int:
    rows = db.query(Interaction).filter(
        Interaction.patient_id == patient_id,
        Interaction.interaction_date >= period_start,
        Interaction.interaction_date <= period_end,
    ).all()
    return sum(i.duration_minutes for i in rows)


# ── Recovery score (practice algorithm, 0–100) ───────────────────────────────

def compute_recovery_score(db: Session, patient_id: int, period_start: date, period_end: date) -> dict:
    """
    Practice scoring model combining exercise adherence, pain trend, activity
    level, and monitoring consistency.  Not a clinical standard — for demo purposes.
    """
    checkins = db.query(CheckIn).filter(
        CheckIn.patient_id == patient_id,
        CheckIn.checkin_date >= period_start,
        CheckIn.checkin_date <= period_end,
    ).order_by(CheckIn.checkin_date.asc()).all()

    if not checkins:
        return {"score": None, "components": {}, "trend": "insufficient_data"}

    # 1. Exercise adherence (0–25 pts)
    adherence_pct = sum(1 for c in checkins if c.exercises_completed) / len(checkins)
    adherence_pts = round(adherence_pct * 25)

    # 2. Pain improvement (0–25 pts) — compare first third to last third
    third = max(1, len(checkins) // 3)
    early_pain = sum(c.pain_score for c in checkins[:third]) / third
    recent_pain = sum(c.pain_score for c in checkins[-third:]) / third
    pain_improvement = max(0, early_pain - recent_pain)  # positive = improving
    pain_pts = min(25, round(pain_improvement / 10 * 25 * 2))

    # 3. Activity level via steps (0–25 pts)
    steps_values = [c.steps for c in checkins if c.steps is not None]
    if steps_values:
        avg_steps = sum(steps_values) / len(steps_values)
        # Target ~5000 steps/day for post-op recovery
        activity_pts = min(25, round(avg_steps / 5000 * 25))
    else:
        activity_pts = 0

    # 4. Monitoring consistency (0–25 pts)
    monitoring_days = get_monitoring_days_count(db, patient_id, period_start, period_end)
    consistency_pts = min(25, round(monitoring_days / 16 * 25))

    total = adherence_pts + pain_pts + activity_pts + consistency_pts

    # Trend direction
    if len(checkins) >= 6:
        mid = len(checkins) // 2
        early_avg = sum(c.pain_score for c in checkins[:mid]) / mid
        recent_avg = sum(c.pain_score for c in checkins[mid:]) / (len(checkins) - mid)
        trend = "improving" if recent_avg < early_avg - 0.5 else "declining" if recent_avg > early_avg + 0.5 else "stable"
    else:
        trend = "insufficient_data"

    return {
        "score": total,
        "grade": "A" if total >= 80 else "B" if total >= 65 else "C" if total >= 50 else "D",
        "trend": trend,
        "components": {
            "exercise_adherence": adherence_pts,
            "pain_improvement": pain_pts,
            "activity_level": activity_pts,
            "monitoring_consistency": consistency_pts,
        },
    }


# ── Risk flags ────────────────────────────────────────────────────────────────

def compute_risk_flags(db: Session, patient_id: int, period_start: date, period_end: date) -> list[dict]:
    checkins = db.query(CheckIn).filter(
        CheckIn.patient_id == patient_id,
        CheckIn.checkin_date >= period_start,
        CheckIn.checkin_date <= period_end,
    ).order_by(CheckIn.checkin_date.desc()).all()

    flags = []

    if not checkins:
        return flags

    recent = checkins[:3]  # last 3 days

    # High pain
    if all(c.pain_score >= 7 for c in recent):
        flags.append({"level": "high", "message": "Pain score ≥7 for 3+ consecutive days", "metric": "pain"})
    elif any(c.pain_score >= 8 for c in recent):
        flags.append({"level": "medium", "message": "Pain spike detected (≥8/10)", "metric": "pain"})

    # Low adherence
    missed = sum(1 for c in recent if not c.exercises_completed)
    if missed >= 3:
        flags.append({"level": "high", "message": "No exercises completed in last 3 days", "metric": "adherence"})
    elif missed >= 2:
        flags.append({"level": "medium", "message": "Exercises missed 2 of last 3 days", "metric": "adherence"})

    # Low steps
    step_values = [c.steps for c in recent if c.steps is not None]
    if step_values and sum(step_values) / len(step_values) < 800:
        flags.append({"level": "medium", "message": "Average steps < 800/day (very low mobility)", "metric": "steps"})

    # Low SpO2
    for c in recent:
        if c.extra_metrics:
            spo2 = c.extra_metrics.get("oxygen_saturation")
            if spo2 and spo2 < 94:
                flags.append({"level": "high", "message": f"Low SpO₂ detected ({spo2:.0f}%) — consult physician", "metric": "oxygen_saturation"})
                break
            hr = c.extra_metrics.get("heart_rate_avg") or c.heart_rate_avg
            if hr and hr > 105:
                flags.append({"level": "medium", "message": f"Elevated resting heart rate ({hr:.0f} bpm)", "metric": "heart_rate"})
                break

    # No check-in in 3+ days
    latest_date = checkins[0].checkin_date
    days_since = (date.today() - latest_date).days
    if days_since >= 3:
        flags.append({"level": "medium", "message": f"No check-in for {days_since} days", "metric": "engagement"})

    return flags


# ── CPT eligibility ───────────────────────────────────────────────────────────

def get_eligible_cpt_codes(
    db: Session,
    patient_id: int,
    period_start: date | None = None,
    period_end: date | None = None,
    is_first_month: bool = False,
) -> list[dict]:
    today = date.today()
    if period_start is None:
        period_start = get_period_start(today)
    if period_end is None:
        period_end = today

    monitoring_days = get_monitoring_days_count(db, patient_id, period_start, period_end)
    clinician_minutes = get_clinician_minutes(db, patient_id, period_start, period_end)
    has_sync = db.query(Interaction).filter(
        Interaction.patient_id == patient_id,
        Interaction.interaction_date >= period_start,
        Interaction.interaction_date <= period_end,
    ).count() > 0

    codes = []

    if is_first_month:
        codes.append({
            "code": "98975", "description": "RTM setup and patient education",
            "eligible": True, "reimbursement": "$19",
            "reason": "Billed once at enrollment",
        })

    if 2 <= monitoring_days <= 15:
        codes.append({
            "code": "98985", "description": "MSK device supply, limited monitoring",
            "eligible": True, "reimbursement": "$45",
            "reason": f"{monitoring_days} monitoring days this period (2–15 qualifies)",
        })

    if monitoring_days >= 16:
        codes.append({
            "code": "98977", "description": "MSK remote therapeutic monitoring device supply",
            "eligible": True, "reimbursement": "$47",
            "reason": f"{monitoring_days} monitoring days this period (≥16 required)",
        })

    if 10 <= clinician_minutes < 20 and has_sync:
        codes.append({
            "code": "98979", "description": "RTM treatment management, 10–19 min",
            "eligible": True, "reimbursement": "$27",
            "reason": f"{clinician_minutes} min clinician time + synchronous interaction",
        })

    if clinician_minutes >= 20 and has_sync:
        codes.append({
            "code": "98980", "description": "RTM treatment management, first 20 min",
            "eligible": True, "reimbursement": "$48",
            "reason": f"{clinician_minutes} min clinician time + synchronous interaction",
        })

    for i in range((clinician_minutes - 20) // 20 if clinician_minutes > 40 else 0):
        codes.append({
            "code": "98981", "description": f"RTM treatment management, additional block #{i + 1}",
            "eligible": True, "reimbursement": "$37",
            "reason": f"Additional 20-min increment #{i + 1}",
        })

    # Not-yet-eligible progress indicators
    if monitoring_days < 2:
        codes.append({"code": "98985", "description": "MSK device supply, limited monitoring",
            "eligible": False, "reimbursement": "$45",
            "reason": f"Need {2 - monitoring_days} more monitoring days (have {monitoring_days})"})
    if monitoring_days < 16:
        codes.append({"code": "98977", "description": "MSK remote therapeutic monitoring device supply",
            "eligible": False, "reimbursement": "$47",
            "reason": f"Need {16 - monitoring_days} more monitoring days (have {monitoring_days})"})
    if not has_sync:
        codes.append({"code": "98980", "description": "RTM treatment management, first 20 min",
            "eligible": False, "reimbursement": "$48",
            "reason": "No synchronous interaction logged this period"})

    return codes


# ── Full billing summary ──────────────────────────────────────────────────────

def get_billing_summary(db: Session, patient_id: int) -> dict:
    today = date.today()
    period_start = get_period_start(today)
    monitoring_days = get_monitoring_days_count(db, patient_id, period_start, today)
    clinician_minutes = get_clinician_minutes(db, patient_id, period_start, today)
    all_codes = get_eligible_cpt_codes(db, patient_id)
    eligible_codes = [c for c in all_codes if c["eligible"]]
    total = sum(float(c["reimbursement"].replace("$", "")) for c in eligible_codes)
    recovery = compute_recovery_score(db, patient_id, period_start, today)
    flags = compute_risk_flags(db, patient_id, period_start, today)

    return {
        "period_start": period_start.isoformat(),
        "period_end": today.isoformat(),
        "monitoring_days": monitoring_days,
        "monitoring_days_target": 16,
        "clinician_minutes": clinician_minutes,
        "eligible_cpt_codes": eligible_codes,
        "all_cpt_codes": all_codes,
        "estimated_reimbursement": f"${total:.2f}",
        "recovery_score": recovery,
        "risk_flags": flags,
    }
