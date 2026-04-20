"""
Generates a comprehensive beginner-friendly PDF tutorial for the RTM app.
Run: python3 generate_tutorial.py
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from io import BytesIO

# ── Colours ──────────────────────────────────────────────────────────────────
BLUE       = colors.HexColor("#1a56db")
DARK       = colors.HexColor("#111827")
GRAY       = colors.HexColor("#374151")
LIGHT      = colors.HexColor("#f3f4f6")
BORDER     = colors.HexColor("#d1d5db")
GREEN      = colors.HexColor("#059669")
PURPLE     = colors.HexColor("#7c3aed")
ORANGE     = colors.HexColor("#d97706")
RED        = colors.HexColor("#dc2626")
CODE_BG    = colors.HexColor("#1e1e2e")
CODE_FG    = colors.HexColor("#cdd6f4")
ACCENT     = colors.HexColor("#e0f2fe")

# ── Styles ────────────────────────────────────────────────────────────────────
SS = getSampleStyleSheet()

def style(name, **kw):
    return ParagraphStyle(name, **kw)

H1    = style("H1",  fontSize=26, textColor=BLUE,  fontName="Helvetica-Bold",  spaceAfter=6,  spaceBefore=0,  leading=32)
H2    = style("H2",  fontSize=17, textColor=DARK,  fontName="Helvetica-Bold",  spaceAfter=4,  spaceBefore=18, leading=22)
H3    = style("H3",  fontSize=13, textColor=BLUE,  fontName="Helvetica-Bold",  spaceAfter=4,  spaceBefore=12, leading=17)
H4    = style("H4",  fontSize=11, textColor=GRAY,  fontName="Helvetica-Bold",  spaceAfter=3,  spaceBefore=8,  leading=15)
BODY  = style("BODY",fontSize=10, textColor=GRAY,  fontName="Helvetica",       spaceAfter=5,  leading=16,     alignment=TA_JUSTIFY)
SMALL = style("SM",  fontSize=8,  textColor=colors.HexColor("#6b7280"), fontName="Helvetica", leading=12)
CODE  = style("CODE",fontSize=8,  textColor=CODE_FG, fontName="Courier",       spaceAfter=0,  leading=13, backColor=CODE_BG)
LABEL = style("LBL", fontSize=9,  textColor=colors.white, fontName="Helvetica-Bold", leading=13)
CAPTION = style("CAP", fontSize=8, textColor=colors.HexColor("#6b7280"), fontName="Helvetica-Oblique", spaceAfter=6, leading=11)

def hr(): return HRFlowable(width="100%", thickness=1, color=BORDER, spaceAfter=10, spaceBefore=4)
def gap(n=8): return Spacer(1, n)

def p(text, st=BODY): return Paragraph(text, st)
def caption(text): return Paragraph(text, CAPTION)

def h2(text): return p(text, H2)
def h3(text): return p(text, H3)
def h4(text): return p(text, H4)

def badge(text, color=BLUE):
    return Table([[Paragraph(text, LABEL)]], colWidths=[None],
        style=TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), color),
            ("PADDING",    (0,0), (-1,-1), 5),
            ("ROUNDEDCORNERS", [4]),
        ]))

def info_box(text, color=ACCENT, border=BLUE):
    return Table([[Paragraph(text, BODY)]], colWidths=[6.5*inch],
        style=TableStyle([
            ("BACKGROUND",   (0,0), (-1,-1), color),
            ("LEFTPADDING",  (0,0), (-1,-1), 12),
            ("RIGHTPADDING", (0,0), (-1,-1), 12),
            ("TOPPADDING",   (0,0), (-1,-1), 10),
            ("BOTTOMPADDING",(0,0), (-1,-1), 10),
            ("LINEAFTER",    (0,0), (0,-1),  3, border),
        ]))

def code_block(lines):
    rows = [[Paragraph(line.replace(" ", "&nbsp;").replace("<", "&lt;").replace(">", "&gt;"), CODE)] for line in lines]
    t = Table(rows, colWidths=[6.5*inch])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,-1), CODE_BG),
        ("PADDING",      (0,0), (-1,-1), 6),
        ("TOPPADDING",   (0,0), (0,0),   10),
        ("BOTTOMPADDING",(0,-1),(-1,-1), 10),
    ]))
    return t

def two_col(left_items, right_items, left_w=3.1*inch, right_w=3.4*inch):
    left_text  = "".join(f"• {x}<br/>" for x in left_items)
    right_text = "".join(f"• {x}<br/>" for x in right_items)
    return Table([[Paragraph(left_text, BODY), Paragraph(right_text, BODY)]],
        colWidths=[left_w, right_w],
        style=TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("PADDING",(0,0),(-1,-1),0)]))

def section_header(number, title, subtitle=""):
    rows = [[Paragraph(f"<font color='white'><b>{number}</b></font>", style("N", fontSize=18, fontName="Helvetica-Bold", leading=22)),
             Paragraph(f"<b>{title}</b><br/><font size=9 color='#94a3b8'>{subtitle}</font>", style("T", fontSize=14, fontName="Helvetica-Bold", textColor=colors.white, leading=18))]]
    t = Table(rows, colWidths=[0.55*inch, 5.95*inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), DARK),
        ("PADDING",    (0,0), (-1,-1), 12),
        ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
    ]))
    return t

def flow_table(steps):
    """Horizontal flow diagram."""
    cells = []
    for i, (title, desc) in enumerate(steps):
        cells.append(Paragraph(f"<b>{title}</b><br/><font size=7>{desc}</font>",
            style("FC", fontSize=8, textColor=DARK, leading=11, alignment=TA_CENTER)))
        if i < len(steps) - 1:
            cells.append(Paragraph("→", style("ARR", fontSize=14, textColor=BLUE, alignment=TA_CENTER)))
    col_w = [1.1*inch, 0.2*inch] * len(steps)
    col_w = col_w[:len(cells)]
    t = Table([cells], colWidths=col_w)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-2,-1) if len(steps)>1 else (-1,-1), LIGHT),
        ("PADDING",    (0,0), (-1,-1), 6),
        ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
        ("ALIGN",      (0,0), (-1,-1), "CENTER"),
        ("GRID",       (0,0), (-1,-1), 0, colors.white),
    ]))
    return t

# ─────────────────────────────────────────────────────────────────────────────
#  BUILD DOCUMENT
# ─────────────────────────────────────────────────────────────────────────────

story = []

# ══ COVER PAGE ═══════════════════════════════════════════════════════════════
cover = Table([[
    Paragraph("RTM Platform", style("CV1", fontSize=38, fontName="Helvetica-Bold", textColor=colors.white, leading=44)),
    ],[
    Paragraph("Complete Beginner's Guide", style("CV2", fontSize=18, fontName="Helvetica", textColor=colors.HexColor("#93c5fd"), leading=24)),
    ],[
    Paragraph("How it works · How to use it · How it's built", style("CV3", fontSize=11, fontName="Helvetica", textColor=colors.HexColor("#cbd5e1"), leading=16)),
]],
colWidths=[7*inch])
cover.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(-1,-1), DARK),
    ("PADDING",      (0,0),(-1,-1), 48),
    ("BOTTOMPADDING",(0,0),(0,0),   24),
    ("TOPPADDING",   (0,0),(0,0),   72),
]))
story.append(cover)

# Tag row on cover
tags = Table([[
    Paragraph("<font color='white'><b>FastAPI</b></font>", LABEL),
    Paragraph("<font color='white'><b>SwiftUI</b></font>", LABEL),
    Paragraph("<font color='white'><b>HealthKit</b></font>", LABEL),
    Paragraph("<font color='white'><b>Next.js</b></font>", LABEL),
    Paragraph("<font color='white'><b>SQLite</b></font>", LABEL),
    Paragraph("<font color='white'><b>Medicare RTM</b></font>", LABEL),
]], colWidths=[0.85*inch]*6)
tags.setStyle(TableStyle([
    ("BACKGROUND",  (0,0),(0,-1), BLUE),
    ("BACKGROUND",  (1,0),(1,-1), PURPLE),
    ("BACKGROUND",  (2,0),(2,-1), colors.HexColor("#db2777")),
    ("BACKGROUND",  (3,0),(3,-1), colors.HexColor("#059669")),
    ("BACKGROUND",  (4,0),(4,-1), ORANGE),
    ("BACKGROUND",  (5,0),(5,-1), RED),
    ("PADDING",     (0,0),(-1,-1), 8),
    ("ALIGN",       (0,0),(-1,-1), "CENTER"),
    ("BOTTOMPADDING",(0,0),(-1,-1), 48),
    ("TOPPADDING",  (0,0),(-1,-1), 16),
    ("BACKGROUND",  (0,-1),(-1,-1), DARK),  # cover background behind tags
]))
story.append(tags)
story.append(PageBreak())

# ══ TABLE OF CONTENTS ════════════════════════════════════════════════════════
story += [h2("Table of Contents"), hr(), gap()]

toc_items = [
    ("1", "What is the RTM Platform?",         "The problem it solves and who uses it"),
    ("2", "How the App is Used",               "Patient journey and therapist workflow"),
    ("3", "System Architecture",              "How the three layers connect"),
    ("4", "The Backend (FastAPI)",             "API, database models, billing logic"),
    ("5", "The iOS Patient App (SwiftUI)",     "HealthKit integration, check-in UI"),
    ("6", "The Therapist Dashboard (Next.js)", "React components, data fetching"),
    ("7", "Apple HealthKit Explained",         "What data is collected and how"),
    ("8", "RTM Billing Logic",                 "CPT codes, monitoring days, reimbursement"),
    ("9", "PDF Report Generation",             "How billing reports are auto-created"),
    ("10","Data Flow End-to-End",              "From patient step to Medicare bill"),
]

toc_data = [[Paragraph(f"<b>{n}</b>", H4), Paragraph(f"<b>{t}</b><br/><font size=8 color='#6b7280'>{s}</font>", BODY)] for n,t,s in toc_items]
toc_table = Table(toc_data, colWidths=[0.35*inch, 6.15*inch])
toc_table.setStyle(TableStyle([
    ("ROWBACKGROUNDS", (0,0),(-1,-1), [colors.white, LIGHT]),
    ("PADDING",        (0,0),(-1,-1), 8),
    ("VALIGN",         (0,0),(-1,-1), "MIDDLE"),
    ("TEXTCOLOR",      (0,0),(0,-1),  BLUE),
    ("GRID",           (0,0),(-1,-1), 0.5, BORDER),
]))
story += [toc_table, PageBreak()]

# ══ SECTION 1 — WHAT IS RTM ══════════════════════════════════════════════════
story += [section_header("1", "What is the RTM Platform?", "The problem it solves and who uses it"), gap()]

story += [
    p("RTM stands for <b>Remote Therapeutic Monitoring</b>. This platform helps physiotherapists monitor their patients who are recovering from surgery — from home, automatically, without the patient needing to go to the clinic every day."),
    gap(),
    info_box("<b>The Problem:</b> After surgery (like a knee replacement or rotator cuff repair), patients go home and recover for weeks. The physiotherapist has almost no visibility into what's happening — are they doing their exercises? Is their pain getting worse? Are they walking enough? The only data comes from occasional clinic visits.", ACCENT, BLUE),
    gap(),
    p("This platform solves that by collecting data automatically from the patient's iPhone and Apple Watch, asking daily check-in questions, and sending everything to the therapist's dashboard in real time."),
    gap(),
    h3("The Two Users"),
]

users = Table([
    [Paragraph("<b>Patient</b>", H3), Paragraph("<b>Physiotherapist</b>", H3)],
    [
        Paragraph("• Recovering from surgery at home<br/>• Opens the app once a day<br/>• Answers 3 quick questions<br/>• Apple Health data collected automatically<br/>• Sees their own recovery progress", BODY),
        Paragraph("• Works at a physiotherapy clinic<br/>• Opens the web dashboard<br/>• Sees all patients at once<br/>• Reviews trends, flags, billing status<br/>• Downloads Medicare billing reports", BODY),
    ]
], colWidths=[3.25*inch, 3.25*inch])
users.setStyle(TableStyle([
    ("BACKGROUND", (0,0),(0,0), BLUE),
    ("BACKGROUND", (1,0),(1,0), PURPLE),
    ("TEXTCOLOR",  (0,0),(-1,0), colors.white),
    ("BACKGROUND", (0,1),(0,1), colors.HexColor("#eff6ff")),
    ("BACKGROUND", (1,1),(1,1), colors.HexColor("#f5f3ff")),
    ("PADDING",    (0,0),(-1,-1), 12),
    ("VALIGN",     (0,0),(-1,-1), "TOP"),
    ("GRID",       (0,0),(-1,-1), 0.5, BORDER),
]))
story += [users, gap(), h3("Medicare Reimbursement — Why Clinics Pay for This")]
story += [
    p("The US government (Medicare/CMS) pays clinics for remotely monitoring patients using specific billing codes called <b>CPT codes</b>. The platform automatically tracks whether each patient qualifies for these codes and generates the documentation needed to claim the money."),
    gap(),
]

cpt_data = [
    ["CPT Code", "What it covers",              "Requirement",              "~Payment"],
    ["98975",    "Initial setup",                "Once per episode",         "$19"],
    ["98985",    "Short monitoring (MSK)",       "2–15 days of data/month",  "$45"],
    ["98977",    "Standard monitoring (MSK)",    "≥16 days of data/month",   "$47"],
    ["98979",    "Clinician time 10–19 min",     "1 synchronous interaction","$27"],
    ["98980",    "Clinician time ≥20 min",       "1 synchronous interaction","$48"],
    ["98981",    "Additional 20-min blocks",     "Per extra 20 min",         "$37"],
]
ct = Table(cpt_data, colWidths=[0.8*inch, 2.3*inch, 2.1*inch, 1.3*inch])
ct.setStyle(TableStyle([
    ("BACKGROUND",  (0,0),(-1,0),  DARK),
    ("TEXTCOLOR",   (0,0),(-1,0),  colors.white),
    ("FONTNAME",    (0,0),(-1,0),  "Helvetica-Bold"),
    ("FONTSIZE",    (0,0),(-1,-1), 8.5),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white, LIGHT]),
    ("TEXTCOLOR",   (0,1),(0,-1),  BLUE),
    ("FONTNAME",    (0,1),(0,-1),  "Helvetica-Bold"),
    ("TEXTCOLOR",   (3,1),(3,-1),  GREEN),
    ("FONTNAME",    (3,1),(3,-1),  "Helvetica-Bold"),
    ("GRID",        (0,0),(-1,-1), 0.5, BORDER),
    ("PADDING",     (0,0),(-1,-1), 7),
]))
story += [ct, PageBreak()]

# ══ SECTION 2 — HOW THE APP IS USED ═════════════════════════════════════════
story += [section_header("2", "How the App is Used", "Patient journey and therapist workflow"), gap()]

story += [h3("Patient Daily Experience"), gap()]
story.append(flow_table([
    ("Wake up", "Morning"),
    ("Open app", "iPhone"),
    ("See Health\ndata", "Auto-pulled"),
    ("Answer\n3 questions", "Pain, exercises,\nsymptoms"),
    ("Submit", "Sent to\nbackend"),
]))
story += [gap(), caption("Figure: A patient's entire daily interaction — takes under 60 seconds."), gap()]

story += [
    p("The patient opens the iOS app once a day. The app automatically reads from Apple Health in the background (steps, heart rate, sleep, active energy) and displays them. The patient then:"),
    p("&nbsp;&nbsp;<b>1. Sets their pain level</b> using a slider from 0 to 10"),
    p("&nbsp;&nbsp;<b>2. Toggles whether they completed their exercises</b> for the day"),
    p("&nbsp;&nbsp;<b>3. Optionally types any symptoms</b> (swelling, stiffness, etc.)"),
    p("&nbsp;&nbsp;<b>4. Taps Submit</b> — all data is sent to the backend instantly"),
    gap(),
    info_box("<b>Important:</b> The HealthKit data is collected automatically — the patient does not manually enter steps or heart rate. This reduces burden and improves accuracy, which is a core RTM requirement.", ACCENT, BLUE),
    gap(),
    h3("Therapist Dashboard Experience"),
    gap(),
]

story.append(flow_table([
    ("Open\ndashboard", "Browser"),
    ("See all\npatients", "List view"),
    ("Click\npatient", "Detail view"),
    ("Review\ntrends", "Charts & logs"),
    ("Log call\nor message", "Interaction"),
    ("Download\nPDF report", "Billing"),
]))
story += [gap(), caption("Figure: Therapist workflow on the web dashboard."), gap()]

story += [
    p("The physiotherapist opens the dashboard in any browser. They see all their patients listed with at-a-glance stats:"),
    p("&nbsp;&nbsp;• <b>Monitoring days</b> this month (progress bar toward the 16-day billing threshold)"),
    p("&nbsp;&nbsp;• <b>Average pain score</b> and trend direction"),
    p("&nbsp;&nbsp;• <b>Exercise adherence</b> percentage"),
    p("&nbsp;&nbsp;• <b>Billing eligibility badge</b> — whether CPT codes can be claimed"),
    gap(),
    p("Clicking a patient opens their full detail view with interactive charts, the full check-in log, and the billing panel. The therapist can log a phone or video call (required for billing), which updates the CPT eligibility in real time. Finally, they click <b>Download RTM Report</b> to get a ready-to-submit PDF for Medicare billing."),
    PageBreak(),
]

# ══ SECTION 3 — ARCHITECTURE ═════════════════════════════════════════════════
story += [section_header("3", "System Architecture", "How the three layers connect"), gap()]

story += [
    p("The RTM platform has three separate pieces that work together. Understanding how they connect is the key to understanding the whole system."),
    gap(),
]

arch = Table([
    [
        Paragraph("<b>📱 iOS Patient App</b>\n(SwiftUI)", style("AC", fontSize=10, fontName="Helvetica-Bold", textColor=DARK, alignment=TA_CENTER, leading=14)),
        Paragraph("→\nHTTP/JSON\nPOST /checkins", style("ARR2", fontSize=8, textColor=GRAY, alignment=TA_CENTER, leading=12)),
        Paragraph("<b>⚙️ Backend API</b>\n(Python FastAPI)", style("AC", fontSize=10, fontName="Helvetica-Bold", textColor=DARK, alignment=TA_CENTER, leading=14)),
        Paragraph("←→\nHTTP/JSON\nGET /patients", style("ARR2", fontSize=8, textColor=GRAY, alignment=TA_CENTER, leading=12)),
        Paragraph("<b>🖥️ Therapist Dashboard</b>\n(Next.js)", style("AC", fontSize=10, fontName="Helvetica-Bold", textColor=DARK, alignment=TA_CENTER, leading=14)),
    ],
    [
        Paragraph("Reads Apple HealthKit\nShows check-in form\nSends data to API", style("ACS", fontSize=8, textColor=GRAY, alignment=TA_CENTER, leading=12)),
        Paragraph("", BODY),
        Paragraph("SQLite database\nBilling logic\nPDF generation", style("ACS", fontSize=8, textColor=GRAY, alignment=TA_CENTER, leading=12)),
        Paragraph("", BODY),
        Paragraph("Fetches from API\nShows charts & stats\nLog interactions", style("ACS", fontSize=8, textColor=GRAY, alignment=TA_CENTER, leading=12)),
    ]
], colWidths=[1.7*inch, 0.9*inch, 1.7*inch, 0.9*inch, 1.7*inch])
arch.setStyle(TableStyle([
    ("BACKGROUND", (0,0),(0,-1), colors.HexColor("#eff6ff")),
    ("BACKGROUND", (2,0),(2,-1), colors.HexColor("#f0fdf4")),
    ("BACKGROUND", (4,0),(4,-1), colors.HexColor("#f5f3ff")),
    ("PADDING",    (0,0),(-1,-1), 10),
    ("VALIGN",     (0,0),(-1,-1), "MIDDLE"),
    ("ALIGN",      (0,0),(-1,-1), "CENTER"),
    ("GRID",       (0,0),(-1,-1), 0, colors.white),
    ("BOX",        (0,0),(0,-1), 1, BLUE),
    ("BOX",        (2,0),(2,-1), 1, GREEN),
    ("BOX",        (4,0),(4,-1), 1, PURPLE),
]))
story += [arch, gap(), caption("Figure: The three-layer architecture and how data flows between them."), gap()]

story += [
    h3("Folder Structure"),
    code_block([
        "RTM-app/",
        "├── backend/               ← Python FastAPI server",
        "│   ├── main.py            ← App entry point, registers all routes",
        "│   ├── models.py          ← Database table definitions",
        "│   ├── database.py        ← SQLite connection setup",
        "│   ├── routes/            ← API endpoints (patients, checkins, etc.)",
        "│   └── services/          ← Business logic (billing, PDF)",
        "│",
        "├── dashboard/             ← Next.js therapist web app",
        "│   ├── app/page.tsx       ← Root page",
        "│   └── components/        ← PatientList, PatientDetail, Charts",
        "│",
        "└── patient-app/           ← iOS SwiftUI app",
        "    └── RTMPatient/",
        "        ├── RTMPatientApp.swift    ← App entry point",
        "        ├── CheckInView.swift      ← Main patient UI",
        "        ├── HealthKitManager.swift ← All HealthKit logic",
        "        └── APIClient.swift        ← Sends data to backend",
    ]),
    PageBreak(),
]

# ══ SECTION 4 — BACKEND ══════════════════════════════════════════════════════
story += [section_header("4", "The Backend (FastAPI)", "API server, database, and billing logic"), gap()]

story += [
    p("The backend is the brain of the app. It's a Python web server that receives data from the iOS app, stores it in a database, calculates billing eligibility, and serves data to the dashboard. It's built with <b>FastAPI</b>, a modern Python framework."),
    gap(),
    h3("What is an API?"),
    info_box("<b>API</b> stands for Application Programming Interface. Think of it like a waiter at a restaurant. The iOS app (customer) tells the waiter what it wants. The waiter (API) goes to the kitchen (database), gets the data, and brings it back. The iOS app and dashboard never touch the database directly — they always go through the API.", ACCENT, BLUE),
    gap(),
    h3("Database Models — What Data We Store"),
    p("The database has 5 tables. Each table is defined as a Python class in <b>models.py</b>:"),
    gap(),
]

models_data = [
    ["Table",          "What it stores",                                    "Key fields"],
    ["Therapist",      "The physiotherapist's account",                     "name, email, clinic_name"],
    ["Patient",        "Each enrolled post-op patient",                     "name, surgery_type, surgery_date, therapist_id"],
    ["CheckIn",        "One daily submission per patient",                  "pain_score, exercises_completed, steps, heart_rate_avg"],
    ["Interaction",    "Logged phone/video calls by the therapist",         "interaction_type, duration_minutes, interaction_date"],
    ["MonitoringDay",  "One record per day a patient submits data",         "patient_id, day (used for CPT billing counts)"],
]
mt = Table(models_data, colWidths=[1.3*inch, 2.8*inch, 2.4*inch])
mt.setStyle(TableStyle([
    ("BACKGROUND",  (0,0),(-1,0),  DARK),
    ("TEXTCOLOR",   (0,0),(-1,0),  colors.white),
    ("FONTNAME",    (0,0),(-1,0),  "Helvetica-Bold"),
    ("FONTSIZE",    (0,0),(-1,-1), 8.5),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white, LIGHT]),
    ("TEXTCOLOR",   (0,1),(0,-1),  BLUE),
    ("FONTNAME",    (0,1),(0,-1),  "Helvetica-Bold"),
    ("GRID",        (0,0),(-1,-1), 0.5, BORDER),
    ("PADDING",     (0,0),(-1,-1), 7),
    ("VALIGN",      (0,0),(-1,-1), "TOP"),
]))
story += [mt, gap()]

story += [
    h3("API Endpoints — The Routes"),
    p("Each route file in the <b>routes/</b> folder handles a different part of the app:"),
    gap(),
]

routes_data = [
    ["Endpoint",                          "Method", "What it does"],
    ["POST /checkins/",                   "POST",   "Receive daily check-in from iOS app, save to DB, mark monitoring day"],
    ["GET  /patients/{id}/overview",      "GET",    "Return patient stats + billing summary for dashboard"],
    ["GET  /patients/{id}/billing-summary","GET",   "Calculate which CPT codes are currently eligible"],
    ["POST /interactions/",               "POST",   "Log a therapist phone/video call"],
    ["GET  /checkins/patient/{id}/trends","GET",    "Return time-series data for charts (pain, steps, HR)"],
    ["GET  /reports/{id}/pdf",            "GET",    "Generate and return a PDF billing report"],
]
rt = Table(routes_data, colWidths=[2.8*inch, 0.6*inch, 3.1*inch])
rt.setStyle(TableStyle([
    ("BACKGROUND",  (0,0),(-1,0),  DARK),
    ("TEXTCOLOR",   (0,0),(-1,0),  colors.white),
    ("FONTNAME",    (0,0),(-1,0),  "Helvetica-Bold"),
    ("FONTSIZE",    (0,0),(-1,-1), 8.5),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white, LIGHT]),
    ("TEXTCOLOR",   (0,1),(0,-1),  colors.HexColor("#1a56db")),
    ("FONTNAME",    (0,1),(0,-1),  "Courier-Bold"),
    ("GRID",        (0,0),(-1,-1), 0.5, BORDER),
    ("PADDING",     (0,0),(-1,-1), 7),
    ("VALIGN",      (0,0),(-1,-1), "TOP"),
]))
story += [rt, gap()]

story += [
    h3("Example: What Happens When a Check-in is Submitted"),
    p("Here's the exact flow inside <b>routes/checkins.py</b> when the iOS app sends data:"),
    gap(),
    code_block([
        "# 1. iOS app sends a POST request with JSON body:",
        '{  "patient_id": 1,  "pain_score": 4,  "exercises_completed": true,',
        '   "steps": 3200,  "heart_rate_avg": 71.5  ... }',
        "",
        "# 2. FastAPI validates the data using a Pydantic schema",
        "# 3. We check the patient exists and has given consent",
        "# 4. We save the CheckIn record to the database",
        "# 5. We upsert a MonitoringDay record (1 per day per patient)",
        "# 6. We return the saved check-in as JSON back to the app",
    ]),
    PageBreak(),
]

# ══ SECTION 5 — iOS APP ══════════════════════════════════════════════════════
story += [section_header("5", "The iOS Patient App (SwiftUI)", "HealthKit integration and check-in UI"), gap()]

story += [
    p("The iOS app is built with <b>SwiftUI</b>, Apple's modern framework for building iPhone and iPad apps. It has 4 Swift files, each with a distinct responsibility."),
    gap(),
    h3("The 4 Swift Files"),
]

files_data = [
    ["File",                    "Responsibility"],
    ["RTMPatientApp.swift",     "Entry point — launches the app, sets patientId = 1 for the demo"],
    ["CheckInView.swift",       "The entire UI — pain slider, exercise toggle, HealthKit card, submit button"],
    ["HealthKitManager.swift",  "All Apple HealthKit code — requests permission, reads steps/HR/sleep/energy"],
    ["APIClient.swift",         "Networking — sends check-in data to the backend via HTTP POST"],
]
ft = Table(files_data, colWidths=[2.2*inch, 4.3*inch])
ft.setStyle(TableStyle([
    ("BACKGROUND",  (0,0),(-1,0),  DARK),
    ("TEXTCOLOR",   (0,0),(-1,0),  colors.white),
    ("FONTNAME",    (0,0),(-1,0),  "Helvetica-Bold"),
    ("FONTSIZE",    (0,0),(-1,-1), 9),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white, LIGHT]),
    ("TEXTCOLOR",   (0,1),(0,-1),  BLUE),
    ("FONTNAME",    (0,1),(0,-1),  "Courier-Bold"),
    ("GRID",        (0,0),(-1,-1), 0.5, BORDER),
    ("PADDING",     (0,0),(-1,-1), 8),
]))
story += [ft, gap()]

story += [
    h3("How HealthKit Works in the App"),
    p("HealthKit is Apple's health data platform. All health data on an iPhone (from the phone, Apple Watch, or third-party apps) is stored in a central secure vault. Our app requests read-only access to specific data types."),
    gap(),
    h4("Step 1 — Request Permission"),
    p("On first launch, the app calls <b>requestAuthorization()</b>. iOS shows the user a permission sheet listing exactly what data the app wants to read. The user can approve or deny each type individually."),
    gap(),
    h4("Step 2 — Read Data"),
    p("After permission is granted, <b>collectTodayData()</b> runs 6 async queries in parallel — one for each data type. Each query asks HealthKit for today's data only."),
    gap(),
    code_block([
        "// All 6 queries run at the same time (async let = parallel)",
        "async let steps       = fetchDailySum(.stepCount, unit: .count())",
        "async let heartRate   = fetchAverageHeartRate(for: today)",
        "async let energy      = fetchDailySum(.activeEnergyBurned, unit: .kilocalorie())",
        "async let exerciseMin = fetchDailySum(.appleExerciseTime, unit: .minute())",
        "async let distance    = fetchDailySum(.distanceWalkingRunning, unit: .meter())",
        "async let sleep       = fetchSleepHours(for: today)",
        "",
        "// Wait for all to finish, then bundle into one struct",
        "return HealthKitData(steps: await steps, heartRateAvg: await heartRate, ...)",
    ]),
    gap(),
    h4("Step 3 — Send to Backend"),
    p("Once the user taps Submit, <b>APIClient.submitCheckIn()</b> bundles all the HealthKit data together with the patient's answers and sends it to the backend as a JSON POST request:"),
    gap(),
    code_block([
        'var request = URLRequest(url: URL(string: "http://192.168.1.129:8000/checkins/")!)',
        'request.httpMethod = "POST"',
        'request.setValue("application/json", forHTTPHeaderField: "Content-Type")',
        'request.httpBody = try JSONSerialization.data(withJSONObject: {',
        '    "patient_id": 1,',
        '    "pain_score": 4,',
        '    "steps": 3842,',
        '    "heart_rate_avg": 71.5',
        '    ... all other fields',
        '})',
    ]),
    PageBreak(),
]

# ══ SECTION 6 — DASHBOARD ════════════════════════════════════════════════════
story += [section_header("6", "The Therapist Dashboard (Next.js)", "React components and data fetching"), gap()]

story += [
    p("The therapist dashboard is a <b>Next.js</b> web app — this means it runs in any browser. It's built with <b>React</b> components and <b>TypeScript</b>, and uses <b>Tailwind CSS</b> for styling. It communicates with the backend by making fetch() calls to the API."),
    gap(),
    h3("The Component Tree"),
    p("Every visual piece of the dashboard is a React 'component' — a function that returns HTML-like code. They nest inside each other like Russian dolls:"),
    gap(),
    code_block([
        "page.tsx                    ← Root page, renders the header + PatientList",
        "└── PatientList.tsx         ← Fetches all patients, shows list OR detail view",
        "    ├── PatientCard.tsx     ← One card per patient in the list",
        "    └── PatientDetail.tsx   ← Full detail view for a selected patient",
        "        ├── TrendsChart.tsx ← Pain/steps/HR chart (uses Recharts library)",
        "        └── LogInteractionModal.tsx  ← Pop-up to log a phone/video call",
    ]),
    gap(),
    h3("How Data is Fetched"),
    p("React components fetch data from the backend using the <b>useEffect</b> hook. This runs code when the component first loads on screen:"),
    gap(),
    code_block([
        "// PatientList.tsx — runs once when the page loads",
        "useEffect(() => {",
        "  async function load() {",
        "    // 1. Get list of all patients for therapist #1",
        '    const res = await fetch("http://localhost:8000/patients/?therapist_id=1")',
        "    const patients = await res.json()",
        "",
        "    // 2. For each patient, fetch their full overview stats",
        "    const details = await Promise.all(",
        "      patients.map(p => fetch(`/patients/${p.id}/overview`).then(r => r.json()))",
        "    )",
        "    setOverviews(details)  // Store in state, triggers re-render",
        "  }",
        "  load()",
        "}, [])",
    ]),
    gap(),
    h3("Recharts — The Trend Charts"),
    p("The pain/steps/heart rate charts use a library called <b>Recharts</b>. It takes an array of data objects and renders an SVG chart. The data comes from the <b>GET /checkins/patient/{id}/trends</b> endpoint which returns arrays of dates and values."),
    gap(),
    h3("Logging an Interaction"),
    p("When the therapist clicks <b>Log interaction</b>, a modal pops up (<b>LogInteractionModal.tsx</b>). When they submit it, it sends a POST request to <b>/interactions/</b>. The backend saves it, and the billing summary is re-fetched — if they've now hit 20+ minutes of clinician time, the CPT 98980 badge appears instantly."),
    PageBreak(),
]

# ══ SECTION 7 — HEALTHKIT ════════════════════════════════════════════════════
story += [section_header("7", "Apple HealthKit Explained", "What data is collected and how it works"), gap()]

story += [
    p("HealthKit is Apple's secure health data platform, built into every iPhone. It acts as a central hub — data flows in from your iPhone sensors, Apple Watch, and third-party apps, and is stored encrypted on the device."),
    gap(),
    info_box("<b>Privacy first:</b> HealthKit data never leaves the device without the user explicitly granting permission to a specific app. Our app only requests read access — it cannot write or modify any health data. Users can revoke access at any time from iPhone Settings → Privacy → Health.", ACCENT, BLUE),
    gap(),
    h3("The 6 Data Types We Read"),
]

hk_data = [
    ["HealthKit Type",             "What it measures",              "Why RTM needs it",                "Source"],
    ["stepCount",                  "Daily steps walked",            "Functional mobility proxy",       "iPhone/Watch accelerometer"],
    ["heartRate",                  "Average beats per minute",      "Recovery stress & exertion",      "Apple Watch optical sensor"],
    ["activeEnergyBurned",         "Calories burned from movement", "Overall activity level",          "iPhone/Watch motion sensors"],
    ["appleExerciseTime",          "Minutes of brisk activity",     "Exercise adherence proxy",        "iPhone/Watch"],
    ["distanceWalkingRunning",     "Kilometres walked/run",         "Gait recovery after surgery",     "iPhone/Watch GPS + accel."],
    ["sleepAnalysis",              "Hours of sleep",                "Recovery quality indicator",      "Watch or third-party apps"],
]
ht = Table(hk_data, colWidths=[1.7*inch, 1.5*inch, 1.7*inch, 1.6*inch])
ht.setStyle(TableStyle([
    ("BACKGROUND",  (0,0),(-1,0),  DARK),
    ("TEXTCOLOR",   (0,0),(-1,0),  colors.white),
    ("FONTNAME",    (0,0),(-1,0),  "Helvetica-Bold"),
    ("FONTSIZE",    (0,0),(-1,-1), 8),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white, LIGHT]),
    ("TEXTCOLOR",   (0,1),(0,-1),  colors.HexColor("#db2777")),
    ("FONTNAME",    (0,1),(0,-1),  "Courier-Bold"),
    ("GRID",        (0,0),(-1,-1), 0.5, BORDER),
    ("PADDING",     (0,0),(-1,-1), 6),
    ("VALIGN",      (0,0),(-1,-1), "TOP"),
]))
story += [ht, gap()]

story += [
    h3("How a HealthKit Query Works"),
    p("HealthKit uses a query system. You describe what you want (type, time range, aggregation) and HealthKit returns the result asynchronously. Here's how we fetch steps for today:"),
    gap(),
    code_block([
        "func fetchDailySum(type: HKQuantityTypeIdentifier, unit: HKUnit, for date: Date) async -> Double? {",
        "    // 1. Define the time window (midnight to midnight today)",
        "    let start = Calendar.current.startOfDay(for: date)",
        "    let end   = Calendar.current.date(byAdding: .day, value: 1, to: start)!",
        "",
        "    // 2. Create a predicate (filter) for that time range",
        "    let predicate = HKQuery.predicateForSamples(withStart: start, end: end)",
        "",
        "    // 3. Run a statistics query — sum all step samples for the day",
        "    let query = HKStatisticsQuery(",
        "        quantityType: quantityType,",
        "        quantitySamplePredicate: predicate,",
        "        options: .cumulativeSum        // Add all samples together",
        "    ) { _, stats, _ in",
        "        return stats?.sumQuantity()?.doubleValue(for: .count())",
        "    }",
        "    store.execute(query)",
        "}",
    ]),
    PageBreak(),
]

# ══ SECTION 8 — BILLING LOGIC ════════════════════════════════════════════════
story += [section_header("8", "RTM Billing Logic", "How CPT code eligibility is calculated"), gap()]

story += [
    p("The billing logic lives in <b>backend/services/billing.py</b>. This is the most business-critical part of the app — it determines how much money the clinic can claim from Medicare."),
    gap(),
    h3("The Two Key Metrics"),
    gap(),
]

metrics = Table([
    [Paragraph("<b>Monitoring Days</b>", H3), Paragraph("<b>Clinician Minutes</b>", H3)],
    [
        Paragraph("Number of distinct days in the current 30-day billing period where the patient submitted at least one check-in. Each submission creates a <b>MonitoringDay</b> record.\n\n<b>Threshold:</b> ≥2 days → 98985, ≥16 days → 98977", BODY),
        Paragraph("Total minutes the therapist has spent in documented synchronous interactions (phone or video calls) with the patient this billing period.\n\n<b>Threshold:</b> ≥10 min → 98979, ≥20 min → 98980, +20 more → 98981", BODY),
    ]
], colWidths=[3.25*inch, 3.25*inch])
metrics.setStyle(TableStyle([
    ("BACKGROUND", (0,0),(-1,0), BLUE),
    ("TEXTCOLOR",  (0,0),(-1,0), colors.white),
    ("BACKGROUND", (0,1),(0,1), colors.HexColor("#eff6ff")),
    ("BACKGROUND", (1,1),(1,1), colors.HexColor("#f0fdf4")),
    ("PADDING",    (0,0),(-1,-1), 12),
    ("VALIGN",     (0,0),(-1,-1), "TOP"),
    ("GRID",       (0,0),(-1,-1), 0.5, BORDER),
]))
story += [metrics, gap()]

story += [
    h3("The Eligibility Algorithm"),
    p("Every time the dashboard requests billing data, <b>get_eligible_cpt_codes()</b> runs this logic:"),
    gap(),
    code_block([
        "monitoring_days = count MonitoringDay records this calendar month",
        "clinician_minutes = sum of all Interaction.duration_minutes this month",
        "has_synchronous = any Interaction exists this month",
        "",
        "if 2 <= monitoring_days <= 15:  → eligible for 98985 ($45)",
        "if monitoring_days >= 16:       → eligible for 98977 ($47)",
        "if clinician_minutes >= 10 and has_synchronous:  → eligible for 98979 ($27)",
        "if clinician_minutes >= 20 and has_synchronous:  → eligible for 98980 ($48)",
        "for each extra 20-min block above 40 min:        → eligible for 98981 ($37)",
    ]),
    gap(),
    info_box("<b>Real-time updates:</b> Because this is calculated on every request rather than cached, the billing eligibility updates the moment the therapist logs an interaction or a patient submits a check-in. No manual recalculation needed.", colors.HexColor("#f0fdf4"), GREEN),
    PageBreak(),
]

# ══ SECTION 9 — PDF GENERATION ═══════════════════════════════════════════════
story += [section_header("9", "PDF Report Generation", "How billing reports are automatically created"), gap()]

story += [
    p("When the therapist clicks <b>Download RTM Report</b>, the backend generates a PDF on the fly using a Python library called <b>ReportLab</b> — the same library used to generate this tutorial."),
    gap(),
    h3("What's in the PDF"),
    gap(),
]

pdf_sections = [
    ["Section",              "Content",                                   "Purpose"],
    ["Header",               "Patient name, therapist, billing period",   "Identifies the document"],
    ["Patient Info",         "DOB, surgery type, surgery date",           "Medicare requires this"],
    ["Monitoring Summary",   "Days monitored, clinician time, total $",   "At-a-glance billing status"],
    ["CPT Code Table",       "Each eligible code, amount, and basis",     "The actual billing claim"],
    ["Interaction Log",      "Date, type, duration, notes per call",      "Proves synchronous contact"],
    ["Daily Check-in Log",   "Every day's pain, steps, HR, exercises",    "Proves monitoring occurred"],
    ["Disclaimer",           "Legal text about monitoring purpose",       "HIPAA / compliance"],
]
pt = Table(pdf_sections, colWidths=[1.5*inch, 2.8*inch, 2.2*inch])
pt.setStyle(TableStyle([
    ("BACKGROUND",  (0,0),(-1,0),  DARK),
    ("TEXTCOLOR",   (0,0),(-1,0),  colors.white),
    ("FONTNAME",    (0,0),(-1,0),  "Helvetica-Bold"),
    ("FONTSIZE",    (0,0),(-1,-1), 9),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white, LIGHT]),
    ("TEXTCOLOR",   (0,1),(0,-1),  BLUE),
    ("FONTNAME",    (0,1),(0,-1),  "Helvetica-Bold"),
    ("GRID",        (0,0),(-1,-1), 0.5, BORDER),
    ("PADDING",     (0,0),(-1,-1), 7),
]))
story += [pt, gap()]

story += [
    h3("How It's Generated"),
    p("The endpoint <b>GET /reports/{patient_id}/pdf</b> does the following:"),
    p("&nbsp;&nbsp;<b>1.</b> Fetches the patient, therapist, check-ins, and interactions from the database"),
    p("&nbsp;&nbsp;<b>2.</b> Calls <b>get_billing_summary()</b> to get the CPT eligibility data"),
    p("&nbsp;&nbsp;<b>3.</b> Passes everything to <b>generate_rtm_report()</b> in pdf_generator.py"),
    p("&nbsp;&nbsp;<b>4.</b> ReportLab builds the PDF into an in-memory buffer (no file saved to disk)"),
    p("&nbsp;&nbsp;<b>5.</b> The bytes are returned as an HTTP response with Content-Type: application/pdf"),
    p("&nbsp;&nbsp;<b>6.</b> The browser automatically prompts a download"),
    gap(),
    info_box("The PDF is generated fresh every time it's requested, so it always reflects the most current data. Nothing is pre-generated or cached.", colors.HexColor("#fff7ed"), ORANGE),
    PageBreak(),
]

# ══ SECTION 10 — END TO END ═══════════════════════════════════════════════════
story += [section_header("10", "Data Flow End-to-End", "From patient step to Medicare bill"), gap()]

story += [
    p("Let's trace a single day's data from a patient walking in their living room to a Medicare billing claim. This shows how all the pieces connect."),
    gap(),
]

steps_e2e = [
    ("1. Patient walks", "iPhone accelerometer counts steps → stored in Apple Health"),
    ("2. App opens", "HealthKitManager reads today's step count from HealthKit"),
    ("3. Patient submits", "CheckInView bundles steps + pain score → APIClient.submitCheckIn()"),
    ("4. HTTP POST", "JSON sent to http://192.168.1.129:8000/checkins/ over WiFi"),
    ("5. Backend saves", "FastAPI validates data → CheckIn saved → MonitoringDay upserted"),
    ("6. Therapist reviews", "Dashboard fetches /patients/1/overview → shows updated stats"),
    ("7. Threshold hit", "After 16th day → /billing-summary returns 98977 as eligible"),
    ("8. Call logged", "Therapist logs 20-min video call → clinician_minutes = 20 → 98980 eligible"),
    ("9. PDF generated", "Click Download → /reports/1/pdf → ReportLab builds PDF in memory"),
    ("10. Medicare paid", "Clinic submits CPT codes from PDF → Medicare reimburses ~$95/patient/month"),
]

for num, (title, desc) in enumerate(steps_e2e, 1):
    row_color = colors.HexColor("#eff6ff") if num % 2 == 0 else colors.white
    t = Table([[
        Paragraph(f"<b>{num}</b>", style("SN", fontSize=13, fontName="Helvetica-Bold", textColor=colors.white, alignment=TA_CENTER)),
        Paragraph(f"<b>{title}</b>", style("ST", fontSize=10, fontName="Helvetica-Bold", textColor=DARK)),
        Paragraph(desc, style("SD", fontSize=9, textColor=GRAY, leading=13)),
    ]], colWidths=[0.35*inch, 1.7*inch, 4.45*inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0),(0,-1), BLUE if num <= 5 else PURPLE),
        ("BACKGROUND", (1,0),(-1,-1), row_color),
        ("PADDING",    (0,0),(-1,-1), 8),
        ("VALIGN",     (0,0),(-1,-1), "MIDDLE"),
        ("BOTTOMPADDING", (0,0),(-1,-1), 0),
        ("TOPPADDING",    (0,0),(-1,-1), 0),
        ("GRID",       (0,0),(-1,-1), 0.5, BORDER),
    ]))
    story += [t]

story += [gap(20)]

story += [
    info_box(
        "<b>Summary:</b> The patient does almost nothing — just opens the app and answers 3 questions. "
        "The platform automatically collects HealthKit data, tracks billing thresholds, alerts the therapist to "
        "patient issues, and generates audit-ready Medicare documentation. This is the core value proposition: "
        "turning passive patient data into clinic revenue while improving care.",
        colors.HexColor("#f0fdf4"), GREEN
    ),
    gap(20),
    hr(),
    gap(8),
    p("RTM Platform — Beginner's Guide  |  Generated automatically  |  For internal use only", SMALL),
]

# ── BUILD ──────────────────────────────────────────────────────────────────────
output_path = "/Users/nisargshah/Documents/cs/RTM-app/RTM_Platform_Tutorial.pdf"
doc = SimpleDocTemplate(
    output_path,
    pagesize=letter,
    rightMargin=0.75*inch,
    leftMargin=0.75*inch,
    topMargin=0.65*inch,
    bottomMargin=0.65*inch,
)
doc.build(story)
print(f"✓ Tutorial generated: {output_path}")
