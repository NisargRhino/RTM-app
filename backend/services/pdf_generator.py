"""
Generates RTM-compliant monthly summary PDF reports for Medicare billing.
"""
from io import BytesIO
from datetime import date
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

PRIMARY    = colors.HexColor("#1a56db")
LIGHT_GRAY = colors.HexColor("#f3f4f6")
DARK_GRAY  = colors.HexColor("#374151")
GREEN      = colors.HexColor("#059669")
RED        = colors.HexColor("#dc2626")
AMBER      = colors.HexColor("#d97706")


def generate_rtm_report(patient: dict, therapist: dict, summary: dict, checkins: list, interactions: list) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()
    title_style   = ParagraphStyle("Title",   fontSize=20, textColor=PRIMARY,    spaceAfter=4,  alignment=TA_LEFT, fontName="Helvetica-Bold")
    subtitle_style= ParagraphStyle("Subtitle",fontSize=10, textColor=DARK_GRAY,  spaceAfter=12, alignment=TA_LEFT)
    section_style = ParagraphStyle("Section", fontSize=13, textColor=PRIMARY,    spaceAfter=6,  spaceBefore=14, fontName="Helvetica-Bold")
    body_style    = ParagraphStyle("Body",    fontSize=9,  textColor=DARK_GRAY,  spaceAfter=4,  leading=14)
    small_style   = ParagraphStyle("Small",   fontSize=8,  textColor=colors.HexColor("#6b7280"))

    story = []

    # ── Header ────────────────────────────────────────────────────────────────
    story.append(Paragraph("Remote Therapeutic Monitoring Report", title_style))
    story.append(Paragraph(
        f"Billing Period: {summary['period_start']} to {summary['period_end']}  |  Generated: {date.today().isoformat()}",
        subtitle_style
    ))
    story.append(HRFlowable(width="100%", thickness=2, color=PRIMARY))
    story.append(Spacer(1, 12))

    # ── Patient & Therapist Info ──────────────────────────────────────────────
    info_data = [
        ["PATIENT INFORMATION", "PROVIDER INFORMATION"],
        [
            f"Name: {patient['name']}\nDOB: {patient['date_of_birth']}\nSurgery: {patient['surgery_type']}\nSurgery Date: {patient['surgery_date']}",
            f"Therapist: {therapist['name']}\nClinic: {therapist['clinic_name']}\nEmail: {therapist['email']}"
        ]
    ]
    info_table = Table(info_data, colWidths=[3.5 * inch, 3.5 * inch])
    info_table.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, 0), PRIMARY),
        ("TEXTCOLOR",   (0, 0), (-1, 0), colors.white),
        ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, 0), 9),
        ("BACKGROUND",  (0, 1), (-1, 1), LIGHT_GRAY),
        ("FONTSIZE",    (0, 1), (-1, 1), 9),
        ("VALIGN",      (0, 0), (-1, -1), "TOP"),
        ("PADDING",     (0, 0), (-1, -1), 8),
        ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 16))

    # ── Monitoring Summary ────────────────────────────────────────────────────
    story.append(Paragraph("Monitoring Summary", section_style))
    monitoring_days = summary["monitoring_days"]
    target = summary["monitoring_days_target"]
    met = monitoring_days >= target

    summary_data = [
        ["Metric", "Value", "Status"],
        ["Monitoring Days (billing period)", str(monitoring_days), f"{'MET ✓' if met else f'{target - monitoring_days} days short'}"],
        ["Clinician Review Time", f"{summary['clinician_minutes']} min", "Logged"],
        ["Estimated Reimbursement", summary["estimated_reimbursement"], ""],
    ]

    # Recovery score row
    recovery = summary.get("recovery_score", {})
    if recovery and recovery.get("score") is not None:
        grade = recovery.get("grade", "")
        trend = recovery.get("trend", "")
        trend_str = {"improving": "↑ Improving", "declining": "↓ Declining", "stable": "→ Stable"}.get(trend, "—")
        summary_data.append(["Recovery Score (practice)", f"{recovery['score']}/100  Grade {grade}", trend_str])

    summary_table = Table(summary_data, colWidths=[3 * inch, 1.75 * inch, 2.25 * inch])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0), DARK_GRAY),
        ("TEXTCOLOR",    (0, 0), (-1, 0), colors.white),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
        ("TEXTCOLOR",    (2, 1), (2, 1),  GREEN if met else RED),
        ("FONTNAME",     (2, 1), (2, 1),  "Helvetica-Bold"),
        ("GRID",         (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
        ("PADDING",      (0, 0), (-1, -1), 7),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 8))

    # Recovery score component breakdown
    if recovery and recovery.get("components"):
        comps = recovery["components"]
        comp_data = [["Component", "Score (out of 25)"]]
        labels = {
            "exercise_adherence": "Exercise Adherence",
            "pain_improvement":   "Pain Improvement",
            "activity_level":     "Activity Level (Steps)",
            "monitoring_consistency": "Monitoring Consistency",
        }
        for k, v in comps.items():
            comp_data.append([labels.get(k, k.replace("_", " ").title()), f"{v} / 25"])
        comp_table = Table(comp_data, colWidths=[4 * inch, 3 * inch])
        comp_table.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0), colors.HexColor("#dbeafe")),
            ("TEXTCOLOR",     (0, 0), (-1, 0), PRIMARY),
            ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",      (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
            ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
            ("PADDING",       (0, 0), (-1, -1), 5),
        ]))
        story.append(comp_table)
    story.append(Spacer(1, 12))

    # ── Risk Flags ────────────────────────────────────────────────────────────
    risk_flags = summary.get("risk_flags", [])
    if risk_flags:
        story.append(Paragraph("Clinical Risk Flags", section_style))
        flag_data = [["Level", "Metric", "Message"]]
        for f in risk_flags:
            level_str = f["level"].upper()
            flag_data.append([level_str, f.get("metric", "—").replace("_", " ").title(), f["message"]])
        flag_table = Table(flag_data, colWidths=[0.75 * inch, 1.5 * inch, 4.75 * inch])
        flag_table.setStyle(TableStyle([
            ("BACKGROUND",  (0, 0), (-1, 0), DARK_GRAY),
            ("TEXTCOLOR",   (0, 0), (-1, 0), colors.white),
            ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",    (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
            ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
            ("PADDING",     (0, 0), (-1, -1), 6),
            ("VALIGN",      (0, 0), (-1, -1), "TOP"),
        ]))
        # Colour-code level column
        for row_idx, f in enumerate(risk_flags, start=1):
            col = RED if f["level"] == "high" else AMBER
            flag_table.setStyle(TableStyle([
                ("TEXTCOLOR", (0, row_idx), (0, row_idx), col),
                ("FONTNAME",  (0, row_idx), (0, row_idx), "Helvetica-Bold"),
            ]))
        story.append(flag_table)
        story.append(Spacer(1, 16))

    # ── CPT Billing Codes ─────────────────────────────────────────────────────
    story.append(Paragraph("RTM CPT Billing Eligibility", section_style))
    eligible_codes = summary.get("eligible_cpt_codes", [])
    if eligible_codes:
        cpt_data = [["CPT Code", "Description", "Reimbursement", "Basis"]]
        for c in eligible_codes:
            cpt_data.append([c["code"], c["description"], c["reimbursement"], c["reason"]])
        cpt_table = Table(cpt_data, colWidths=[0.75 * inch, 2.25 * inch, 1 * inch, 3 * inch])
        cpt_table.setStyle(TableStyle([
            ("BACKGROUND",  (0, 0), (-1, 0), DARK_GRAY),
            ("TEXTCOLOR",   (0, 0), (-1, 0), colors.white),
            ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",    (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
            ("TEXTCOLOR",   (0, 1), (0, -1), PRIMARY),
            ("FONTNAME",    (0, 1), (0, -1), "Helvetica-Bold"),
            ("GRID",        (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
            ("PADDING",     (0, 0), (-1, -1), 6),
            ("VALIGN",      (0, 0), (-1, -1), "TOP"),
        ]))
        story.append(cpt_table)
    else:
        story.append(Paragraph("No CPT codes are eligible for this billing period yet.", body_style))
    story.append(Spacer(1, 16))

    # ── Clinician Interactions ────────────────────────────────────────────────
    story.append(Paragraph("Documented Clinician Interactions", section_style))
    if interactions:
        int_data = [["Date", "Type", "Duration", "Notes"]]
        for i in interactions:
            int_data.append([
                i["interaction_date"],
                i["interaction_type"].capitalize(),
                f"{i['duration_minutes']} min",
                (i.get("notes") or "—")[:80],
            ])
        int_table = Table(int_data, colWidths=[1 * inch, 0.9 * inch, 0.9 * inch, 4.2 * inch])
        int_table.setStyle(TableStyle([
            ("BACKGROUND",   (0, 0), (-1, 0), DARK_GRAY),
            ("TEXTCOLOR",    (0, 0), (-1, 0), colors.white),
            ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",     (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
            ("GRID",         (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
            ("PADDING",      (0, 0), (-1, -1), 6),
        ]))
        story.append(int_table)
    else:
        story.append(Paragraph("No interactions logged this period.", body_style))
    story.append(Spacer(1, 16))

    # ── Daily Check-in Log ────────────────────────────────────────────────────
    story.append(Paragraph("Patient Daily Check-in Log", section_style))
    if checkins:
        ci_data = [["Date", "Pain", "Ex.", "Steps", "HR (bpm)", "Sleep (hr)", "SpO₂", "Notes"]]
        for c in checkins:
            extra = c.get("extra_metrics") or {}
            spo2 = extra.get("oxygen_saturation")
            ci_data.append([
                c["checkin_date"],
                str(c["pain_score"]),
                "Y" if c["exercises_completed"] else "N",
                str(c.get("steps") or "—"),
                f"{c['heart_rate_avg']:.0f}" if c.get("heart_rate_avg") else "—",
                f"{c['sleep_hours']:.1f}" if c.get("sleep_hours") is not None else "—",
                f"{spo2:.0f}%" if spo2 is not None else "—",
                (c.get("symptoms") or "—")[:35],
            ])
        ci_table = Table(
            ci_data,
            colWidths=[0.85*inch, 0.45*inch, 0.35*inch, 0.65*inch, 0.75*inch, 0.7*inch, 0.55*inch, 2.65*inch]
        )
        ci_table.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0), DARK_GRAY),
            ("TEXTCOLOR",     (0, 0), (-1, 0), colors.white),
            ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",      (0, 0), (-1, -1), 7.5),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
            ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
            ("PADDING",       (0, 0), (-1, -1), 5),
        ]))
        story.append(ci_table)

        # Extended HealthKit metrics summary (latest values)
        story.append(Spacer(1, 10))
        story.append(Paragraph("Latest Extended HealthKit Metrics", section_style))

        latest = next((c for c in checkins if c.get("extra_metrics")), None)
        if latest and latest.get("extra_metrics"):
            em = latest["extra_metrics"]
            METRIC_LABELS = {
                "walking_speed":           ("Walking Speed",        "km/h"),
                "walking_step_length":     ("Step Length",          "m"),
                "walking_asymmetry":       ("Gait Asymmetry",       "%"),
                "walking_double_support":  ("Double Support %",     "%"),
                "stair_ascent_speed":      ("Stair Ascent",         "m/s"),
                "stair_descent_speed":     ("Stair Descent",        "m/s"),
                "six_min_walk_distance":   ("6-Min Walk",           "m"),
                "resting_heart_rate":      ("Resting HR",           "bpm"),
                "walking_heart_rate_avg":  ("Walking HR",           "bpm"),
                "heart_rate_variability":  ("HRV",                  "ms"),
                "vo2_max":                 ("VO₂ Max",              "ml/kg/min"),
                "respiratory_rate":        ("Respiratory Rate",     "br/min"),
                "oxygen_saturation":       ("SpO₂",                 "%"),
                "body_temperature":        ("Body Temp",            "°C"),
                "sleep_deep_hours":        ("Deep Sleep",           "hr"),
                "sleep_rem_hours":         ("REM Sleep",            "hr"),
                "sleep_core_hours":        ("Core Sleep",           "hr"),
                "basal_energy_kcal":       ("Basal Energy",         "kcal"),
                "flights_climbed":         ("Flights Climbed",      ""),
                "weight_kg":               ("Weight",               "kg"),
                "bmi":                     ("BMI",                  ""),
                "body_fat_pct":            ("Body Fat",             "%"),
                "lean_mass_kg":            ("Lean Mass",            "kg"),
            }
            rows = []
            for key, (label, unit) in METRIC_LABELS.items():
                val = em.get(key)
                if val is not None:
                    rows.append([label, f"{val:.1f} {unit}".strip()])
            if rows:
                # Two-column layout
                paired = []
                for idx in range(0, len(rows), 2):
                    left = rows[idx]
                    right = rows[idx + 1] if idx + 1 < len(rows) else ["", ""]
                    paired.append([left[0], left[1], right[0], right[1]])
                ext_table = Table(paired, colWidths=[2 * inch, 1.5 * inch, 2 * inch, 1.5 * inch])
                ext_table.setStyle(TableStyle([
                    ("FONTSIZE",      (0, 0), (-1, -1), 8),
                    ("FONTNAME",      (0, 0), (0, -1),  "Helvetica-Bold"),
                    ("FONTNAME",      (2, 0), (2, -1),  "Helvetica-Bold"),
                    ("TEXTCOLOR",     (0, 0), (0, -1),  DARK_GRAY),
                    ("TEXTCOLOR",     (2, 0), (2, -1),  DARK_GRAY),
                    ("ROWBACKGROUNDS",(0, 0), (-1, -1), [colors.white, LIGHT_GRAY]),
                    ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
                    ("PADDING",       (0, 0), (-1, -1), 5),
                ]))
                story.append(Paragraph(f"Source: check-in on {latest['checkin_date']}", small_style))
                story.append(ext_table)
            else:
                story.append(Paragraph("No extended HealthKit metrics recorded.", body_style))
        else:
            story.append(Paragraph("No extended HealthKit metrics recorded.", body_style))
    else:
        story.append(Paragraph("No check-ins recorded this period.", body_style))

    # ── Footer ────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#d1d5db")))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "This report is generated by the RTM Platform for the sole purpose of supporting Medicare RTM CPT code billing. "
        "All data is collected in compliance with HIPAA and applicable privacy regulations. "
        "Recovery scores and risk thresholds are practice/demo values — verify against current clinical guidelines before clinical use. "
        "This monitoring is for therapy tracking only and is not a substitute for emergency medical care.",
        small_style
    ))

    doc.build(story)
    return buffer.getvalue()
