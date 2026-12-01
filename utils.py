"""Helper functions for VitalShield / GlucoGuard: database, alerts, XAI contributions,
cardio-metabolic index, lab report parser, calorie estimate and PDF report."""

import re
import sqlite3
from contextlib import closing

import numpy as np
import pandas as pd
from fpdf import FPDF

DB_PATH = "vitalshield.db"

COLUMNS = {
    "timestamp": "TEXT", "patient_name": "TEXT", "gender": "TEXT", "age": "INTEGER",
    "height_cm": "REAL", "weight_kg": "REAL", "bmi": "REAL", "smoking_history": "TEXT",
    "hypertension": "INTEGER", "heart_disease": "INTEGER", "glucose": "REAL", "hba1c": "REAL",
    "blood_pressure": "REAL", "cholesterol": "REAL", "risk_level": "INTEGER", "risk_percentage": "REAL",
}

THRESHOLDS = {"glucose": 140, "hba1c": 5.7, "blood_pressure": 135, "cholesterol": 200, "bmi": 27}

ACTIVITY = {
    "Sedentary (little exercise)": 1.2,
    "Light (1-3 days/week)": 1.375,
    "Moderate (3-5 days/week)": 1.55,
    "Active (6-7 days/week)": 1.725,
}

# Healthy baseline reference profile used for local Explainable AI (XAI) perturbation
HEALTHY_BASELINE = {
    "gender": "Female",
    "age": 30,
    "hypertension": 0,
    "heart_disease": 0,
    "smoking_history": "never",
    "bmi": 22.0,
    "hba1c": 5.0,
    "glucose": 95.0,
}

FEATURE_LABELS = {
    "hba1c": "HbA1c Level (%)",
    "glucose": "Blood Glucose (mg/dL)",
    "age": "Patient Age (yrs)",
    "bmi": "Body Mass Index (BMI)",
    "hypertension": "Hypertension History",
    "heart_disease": "Heart Disease History",
    "smoking_history": "Smoking History",
    "gender": "Biological Gender",
}


# ----------------- Database -----------------
def init_db():
    """Create the table, and add any column that an older database file is missing."""
    with closing(sqlite3.connect(DB_PATH)) as con:
        con.execute("CREATE TABLE IF NOT EXISTS assessments (id INTEGER PRIMARY KEY AUTOINCREMENT)")
        existing = {row[1] for row in con.execute("PRAGMA table_info(assessments)")}
        for name, sql_type in COLUMNS.items():
            if name not in existing:
                con.execute(f"ALTER TABLE assessments ADD COLUMN {name} {sql_type}")
        con.commit()


def save_record(record):
    with closing(sqlite3.connect(DB_PATH)) as con:
        pd.DataFrame([record])[list(COLUMNS)].to_sql("assessments", con, if_exists="append", index=False)


def load_records():
    with closing(sqlite3.connect(DB_PATH)) as con:
        return pd.read_sql_query("SELECT * FROM assessments", con)


# ----------------- Health calculations -----------------
def calc_bmi(weight_kg, height_cm):
    return round(weight_kg / (height_cm / 100) ** 2, 1)


def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal"
    if bmi < 30:
        return "Overweight"
    return "Obese"


def calorie_plan(sex, age, weight_kg, height_cm, activity, bmi):
    """Mifflin-St Jeor estimate -> (BMR, maintenance kcal, daily target kcal)."""
    bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + (5 if sex == "Male" else -161)
    maintenance = bmr * ACTIVITY[activity]
    target = max(1200, maintenance - 500) if bmi > THRESHOLDS["bmi"] else maintenance
    return round(bmr), round(maintenance), round(target)




# ----------------- Feature : Lab Report Smart Text Parser -----------------
def parse_lab_report_text(raw_text):
    """
    Extracts clinical biomarkers from pasted diagnostic lab report text using regex patterns.
    Returns a dictionary of detected values.
    """
    extracted = {}
    patterns = {
        "glucose": (r"(?:fasting\s*)?(?:blood\s*)?(?:glucose|sugar|fbs|rbs)\s*[:\-=]?\s*(\d{2,3}(?:\.\d+)?)", 70.0, 300.0),
        "hba1c": (r"(?:hba1c|glycated\s*hemoglobin|a1c)\s*[:\-=]?\s*(\d(?:\.\d+)?)", 3.5, 9.0),
        "bp": (r"(?:systolic\s*)?(?:bp|blood\s*pressure)\s*[:\-=]?\s*(\d{2,3})", 80.0, 200.0),
        "chol": (r"(?:total\s*)?cholesterol\s*[:\-=]?\s*(\d{3}(?:\.\d+)?)", 100.0, 350.0),
        "age": (r"(?:age)\s*[:\-=]?\s*(\d{2})", 18, 80),
        "weight": (r"(?:weight|wt)\s*[:\-=]?\s*(\d{2,3}(?:\.\d+)?)", 30.0, 200.0),
        "height": (r"(?:height|ht)\s*[:\-=]?\s*(\d{3}(?:\.\d+)?)", 100.0, 220.0),
    }
    for key, (pat, low, high) in patterns.items():
        match = re.search(pat, raw_text, flags=re.IGNORECASE)
        if match:
            val = float(match.group(1))
            if low <= val <= high:
                extracted[key] = int(val) if key == "age" else round(val, 1)

    if re.search(r"\b(?:male|m)\b", raw_text, flags=re.IGNORECASE) and not re.search(r"\bfemale\b", raw_text, flags=re.IGNORECASE):
        extracted["gender"] = "Male"
    elif re.search(r"\bfemale\b", raw_text, flags=re.IGNORECASE):
        extracted["gender"] = "Female"

    return extracted


def critical_alerts(a):
    """Plain-text warnings for readings that need medical attention."""
    g, h, bp, chol, bmi = a["glucose"], a["hba1c"], a["blood_pressure"], a["cholesterol"], a["bmi"]
    checks = [
        (h >= 6.5, f"HbA1c of {h:.1f}% is in the diabetes range (6.5% or higher). Please see a doctor soon."),
        (5.7 <= h < 6.5, f"HbA1c of {h:.1f}% is in the pre-diabetes range (5.7-6.4%). Please consult a doctor."),
        (g >= 200, f"Blood glucose of {g:.0f} mg/dL is very high. Please see a doctor soon."),
        (140 <= g < 200, f"Blood glucose of {g:.0f} mg/dL is above the normal range. Please consult a doctor."),
        (g < 70, f"Blood glucose of {g:.0f} mg/dL is below the normal range (70 mg/dL). Recheck it and "
                 "consult a doctor if you feel weak, dizzy or sweaty."),
        (bp >= 180, f"Systolic BP of {bp:.0f} mmHg is in the hypertensive-crisis range. Seek urgent "
                    "medical care if you have chest pain, severe headache or breathlessness."),
        (140 <= bp < 180, f"Systolic BP of {bp:.0f} mmHg is high. Please get it checked by a doctor."),
        (chol >= 240, f"Cholesterol of {chol:.0f} mg/dL is high. Please consult a doctor."),
        (bmi >= 35, f"BMI of {bmi} is in the class II obesity range or above. Medical guidance is recommended."),
        (bmi < 18.5, f"BMI of {bmi} is underweight. A nutrition check-up is recommended."),
    ]
    return [message for condition, message in checks if condition]


# ----------------- PDF report -----------------
def _safe(text):
    """The built-in PDF fonts only support Latin-1 characters."""
    return str(text).encode("latin-1", "replace").decode("latin-1")


def build_pdf(a):
    """Return the assessment report as PDF bytes. Headings are size 14, normal text size 12."""
    pdf = FPDF()
    pdf.add_page()

    def text(content, size=12, style=""):
        pdf.set_font("Helvetica", style, size)
        pdf.multi_cell(0, 8, _safe(content), new_x="LMARGIN", new_y="NEXT")

    text("GlucoGuard - Clinical Screening Report", 14, "B")
    text(f"Patient: {a['patient_name']}    Date: {a['timestamp']}")
    pdf.ln(3)

    text("Diabetes Risk Summary", 14, "B")
    status = "HIGH DIABETES RISK FLAGGED" if a["risk_level"] == 1 else "LOW DIABETES RISK"
    text(f"Diabetes Screening: {status} (Probability: {a['risk_percentage']:.1f}%)")
    pdf.ln(3)

    text("Patient Details and Vitals", 14, "B")
    yes_no = {1: "Yes", 0: "No"}
    rows = [
        ("Measure", "Value", "Normal range"),
        ("Age / Gender", f"{a['age']} years / {a['gender']}", "-"),
        ("Height / Weight", f"{a['height_cm']:.0f} cm / {a['weight_kg']:.1f} kg", "-"),
        ("BMI", f"{a['bmi']} ({bmi_category(a['bmi'])})", "18.5 - 24.9"),
        ("Blood Glucose", f"{a['glucose']:.0f} mg/dL", "< 140 mg/dL"),
        ("HbA1c", f"{a['hba1c']:.1f} %", "< 5.7 %"),
        ("Systolic BP", f"{a['blood_pressure']:.0f} mmHg", "< 120 mmHg"),
        ("Cholesterol", f"{a['cholesterol']:.0f} mg/dL", "< 200 mg/dL"),
        ("Hypertension", yes_no[a["hypertension"]], "-"),
        ("Heart Disease", yes_no[a["heart_disease"]], "-"),
        ("Smoking History", a["smoking_history"], "-"),
    ]
    for i, row in enumerate(rows):
        pdf.set_font("Helvetica", "B" if i == 0 else "", 12)
        for width, cell in zip((60, 70, 60), row):
            pdf.cell(width, 8, _safe(cell), border=1)
        pdf.ln()
    pdf.ln(3)

    alerts = critical_alerts(a)
    if alerts:
        text("Clinical Alerts", 14, "B")
        for message in alerts:
            text(f"- {message}")
        pdf.ln(3)

    text("Disclaimer", 14, "B")
    text("This report comes from a machine-learning screening tool and is not a medical diagnosis. "
         "Please consult a qualified doctor.", style="I")
    return bytes(pdf.output())
