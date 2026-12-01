"""
GlucoGuard (VitalShield) - Upgraded Streamlit Frontend Application

Pages:
1. Health Check     - Clinical presets / Lab report auto-fill, ML diabetes-risk estimate,
                      Explainable AI feature attribution, What-If simulator, Cardio-Metabolic Index & PDF report.
2. Health Trends    - Overall dashboard or one patient's reading-by-reading history.
3. Nutrition Guide  - Calorie estimate and diet charts based on the latest result and food preference.

Run:      streamlit run app.py
Install:  pip install numpy pandas matplotlib scikit-learn streamlit seaborn fpdf2
Keep in one folder: app.py, utils.py, diet_data.py, style.css and model/healthcare_model.pkl
"""

import os
import pickle
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from diet_data import (ALLOWED_TAGS, DIETS, GENERAL_DIET, MEAL_ICONS, MEAL_SWAP_DB,
                       MORE_OPTIONS, WELLNESS_DIET)
from utils import (ACTIVITY, THRESHOLDS, bmi_category, build_pdf, calc_bmi, calorie_plan,
                 critical_alerts, init_db,
                   load_records, parse_lab_report_text, save_record)

st.set_page_config(
    page_title="GlucoGuard | AI Health & Risk Simulator",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="expanded"
)
st.markdown(f"<style>{(Path(__file__).parent / 'style.css').read_text()}</style>", unsafe_allow_html=True)
init_db()

# Clinical Demo Presets for 1-Click Testing & Viva Walkthroughs
CLINICAL_PRESETS = {
    "Custom Input (Manual)": None,
    "🟢 Healthy Active Adult (Low Risk)": {
        "patient_name": "Aarav Sharma", "gender": "Male", "age": 29, "height": 175.0, "weight": 68.0,
        "smoking": "never", "htn": False, "hd": False, "glucose": 92.0, "hba1c": 5.1, "bp": 116.0, "chol": 172.0
    },
    "🟡 Borderline Pre-Diabetic (Moderate Risk)": {
        "patient_name": "Meera Nair", "gender": "Female", "age": 48, "height": 160.0, "weight": 74.0,
        "smoking": "never", "htn": True, "hd": False, "glucose": 148.0, "hba1c": 6.2, "bp": 142.0, "chol": 218.0
    },
    "🔴 High-Risk Cardio-Metabolic (Flagged)": {
        "patient_name": "Rajesh Verma", "gender": "Male", "age": 61, "height": 168.0, "weight": 94.0,
        "smoking": "former", "htn": True, "hd": True, "glucose": 225.0, "hba1c": 7.4, "bp": 158.0, "chol": 255.0
    },
}


@st.cache_resource
def load_model():
    model_path = os.path.join("model", "healthcare_model.pkl")
    if not os.path.exists(model_path):
        st.warning("Model file not found! Please run 2_model_training.ipynb first.")
        return None
    try:
        with open(model_path, "rb") as file:
            return pickle.load(file)
    except Exception as e:
        st.error(f"Error loading model pickle: {e}")
        return None


def render_meals(meals, preference, css_class="diet-include"):
    """Show Breakfast / Lunch / Dinner boxes, keeping only foods that match the preference."""
    allowed = ALLOWED_TAGS[preference]
    for col, (meal, items) in zip(st.columns(3), meals.items()):
        points = "".join(f"<li><b>{name}:</b> {desc}</li>" for name, desc, tag in items if tag in allowed)
        col.markdown(
            f'<div class="diet-box {css_class}"><h4>{MEAL_ICONS[meal]} {meal}</h4><ul>{points}</ul></div>',
            unsafe_allow_html=True,
        )




def show_results(a, model, feature_names, threshold):
    """Display saved assessment, Explainable AI chart, Cardio-Metabolic Index, and What-If Simulator."""
    st.markdown("---")
    st.markdown("## 📊 Analysis Results")
    res_col1, res_col2 = st.columns([2, 1], gap="medium")

    with res_col1:
        if a["risk_level"] == 1:
            st.error(
                f"### ⚠️ ALERT: High Diabetes Risk Flagged\n\n"
                f"The estimated risk exceeds the screening cutoff (**{threshold * 100:.1f}%**), flagging this patient for physician follow-up.\n\n"
                f"**Model Risk Probability Score:** **{a['risk_percentage']:.1f}%**"
            )
        else:
            st.success(
                f"### ✅ STATUS: Low Diabetes Risk\n\n"
                f"The estimated risk is below the screening cutoff (**{threshold * 100:.1f}%**). Maintain healthy lifestyle habits.\n\n"
                f"**Model Risk Probability Score:** **{a['risk_percentage']:.1f}%**"
            )

    with res_col2:
        if a["risk_level"] == 1:
            st.info("👉 Review the **Nutrition Guide** tab for targeted meal plans.")
        else:
            st.success("👉 Check **Nutrition Guide** for daily wellness calories.")

    for message in critical_alerts(a):
        st.warning(f"🚨 {message}")

    st.markdown("### 🔍 Specific Metric Insights")
    bmi_text = bmi_category(a["bmi"])
    insights = [
        ("Blood Glucose", f"{a['glucose']:.0f} mg/dL", a["glucose"] > THRESHOLDS["glucose"], "Elevated", "Normal"),
        ("HbA1c", f"{a['hba1c']:.1f} %", a["hba1c"] >= THRESHOLDS["hba1c"], "Elevated", "Normal"),
        ("Systolic BP", f"{a['blood_pressure']:.0f} mmHg", a["blood_pressure"] > THRESHOLDS["blood_pressure"], "Elevated", "Normal"),
        ("Total Cholesterol", f"{a['cholesterol']:.0f} mg/dL", a["cholesterol"] > THRESHOLDS["cholesterol"], "High", "Optimal"),
        ("BMI Index", f"{a['bmi']}", a["bmi"] > THRESHOLDS["bmi"], bmi_text, bmi_text),
    ]
    for col, (label, value, is_high, high_text, ok_text) in zip(st.columns(5), insights):
        col.metric(label, value, delta=high_text if is_high else ok_text,
                   delta_color="inverse" if is_high else "off")

 
    # ----------------- UPGRADE 1: INTERACTIVE WHAT-IF LIFESTYLE SIMULATOR -----------------
    st.markdown("---")
    st.markdown("## 🎛️ Interactive 'What-If' Lifestyle & Risk Simulator")
    st.caption("Adjust modifiable targets below to simulate how weight loss or glycemic control changes this patient's predicted risk.")

    with st.container(border=True):
        sim_c1, sim_c2, sim_c3, sim_c4 = st.columns(4)
        sim_weight = sim_c1.slider(
            "Target Weight (kg)", min_value=35.0, max_value=180.0,
            value=float(a["weight_kg"]), step=0.5, key="sim_weight"
        )
        sim_hba1c = sim_c2.slider(
            "Target HbA1c (%)", min_value=4.0, max_value=9.0,
            value=float(a["hba1c"]), step=0.1, key="sim_hba1c"
        )
        sim_glucose = sim_c3.slider(
            "Target Glucose (mg/dL)", min_value=75.0, max_value=280.0,
            value=float(a["glucose"]), step=1.0, key="sim_glucose"
        )
        sim_smoking = sim_c4.selectbox(
            "Smoking Status", ["never", "former", "current", "not current", "ever", "No Info"],
            index=["never", "former", "current", "not current", "ever", "No Info"].index(a["smoking_history"]),
            key="sim_smoking"
        )

        sim_bmi = calc_bmi(sim_weight, a["height_cm"])
        sim_values = {
            "gender": a["gender"],
            "age": a["age"],
            "hypertension": a["hypertension"],
            "heart_disease": a["heart_disease"],
            "smoking_history": sim_smoking,
            "bmi": sim_bmi,
            "hba1c": sim_hba1c,
            "glucose": sim_glucose,
        }
        sim_df = pd.DataFrame([sim_values])[feature_names]
        sim_prob = round(float(model.predict_proba(sim_df)[0][1]) * 100.0, 1)
        sim_flag = int((sim_prob / 100.0) >= threshold)
        prob_diff = round(sim_prob - a["risk_percentage"], 1)

        m1, m2, m3 = st.columns(3)
        m1.metric("Simulated BMI", f"{sim_bmi} ({bmi_category(sim_bmi)})",
                  delta=f"{sim_bmi - a['bmi']:+.1f} kg/m2", delta_color="inverse")
        m2.metric("Simulated Diabetes Risk", f"{sim_prob:.1f}%",
                  delta=f"{prob_diff:+.1f}% vs. current", delta_color="inverse")
        m3.metric("Simulated Screening Status",
                  "⚠️ High Risk" if sim_flag == 1 else "✅ Low Risk",
                  delta="Improved to Low Risk!" if (a["risk_level"] == 1 and sim_flag == 0) else ("Unchanged" if sim_flag == a["risk_level"] else "Elevated"),
                  delta_color="normal" if (a["risk_level"] == 1 and sim_flag == 0) else "off")

    st.download_button("📄 Download Full Clinical PDF Report", data=build_pdf(a),
                       file_name=f"GlucoGuard_{a['patient_name'].replace(' ', '_')}.pdf",
                       mime="application/pdf")


model_data = load_model()

st.sidebar.markdown("<div class='brand-mark'>GLUCOGUARD</div><p style='color:#b8cbd3; font-size:0.82rem; margin-top:0;'>AI HEALTH & RISK SIMULATOR</p>", unsafe_allow_html=True)
page = st.sidebar.radio("Navigation Menu", ["🧾 Health Check", "📊 Health Trends", "🥗 Nutrition Guide"])
st.sidebar.caption("⚕️ Screening & simulation tool only. Not a medical diagnosis. Trained on 96,146 deduplicated patient records.")

# ----------------- PAGE 1: HEALTH CHECK -----------------
if page == "🧾 Health Check":
    st.markdown('<h1 class="main-title">🩺 Health Assessment & Risk Analysis</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Enter vitals manually, load a clinical demo preset, or paste lab report text to auto-fill.</p>', unsafe_allow_html=True)

    if model_data is None:
        st.error("Please run the `2_model_training.ipynb` notebook first to generate and train the ML model.")
    else:
        model = model_data["model"]
        feature_names = model_data["features"]
        threshold = model_data.get("threshold", 0.5)

        # ----------------- UPGRADE 4: SMART LAB PARSER & CLINICAL PRESETS -----------------
        with st.expander("⚡ Quick Fill: Clinical Demo Presets or Paste Lab Report Text", expanded=False):
            q_col1, q_col2 = st.columns([1, 1.3], gap="large")
            with q_col1:
                preset_choice = st.selectbox("Load Sample Patient Profile", list(CLINICAL_PRESETS.keys()))
                if CLINICAL_PRESETS[preset_choice] is not None:
                    st.info(f"Loaded **{preset_choice}** into the form below.")
            with q_col2:
                lab_text = st.text_area(
                    "Or paste diagnostic lab text (e.g. 'Age: 54, Male, Weight: 82, Height: 172, Glucose: 168, HbA1c: 6.4, BP: 144, Cholesterol: 225')",
                    height=82,
                    placeholder="Paste lab values here..."
                )
                parsed_vals = parse_lab_report_text(lab_text) if lab_text.strip() else {}
                if parsed_vals:
                    st.success(f"Auto-extracted {len(parsed_vals)} fields: {', '.join(parsed_vals.keys())}")

        base_defaults = {
            "patient_name": "", "gender": "Female", "age": 45, "height": 165.0, "weight": 70.0,
            "smoking": "never", "htn": False, "hd": False, "glucose": 120.0, "hba1c": 5.5, "bp": 125.0, "chol": 195.0
        }
        if CLINICAL_PRESETS[preset_choice] is not None:
            base_defaults.update(CLINICAL_PRESETS[preset_choice])
        if parsed_vals:
            base_defaults.update(parsed_vals)

        col1, col2 = st.columns(2, gap="large")
        with col1:
            st.markdown("### 📋 Patient Details")
            with st.container(border=True):
                patient_name = st.text_input("Patient Name", value=base_defaults["patient_name"], placeholder="Enter patient name")
                gender_col, age_col = st.columns(2)
                gender_opts = ["Female", "Male", "Other"]
                gender = gender_col.selectbox("Gender", gender_opts, index=gender_opts.index(base_defaults["gender"]))
                age = age_col.slider("Age (years)", min_value=18, max_value=80, value=int(base_defaults["age"]))
                height_col, weight_col = st.columns(2)
                height = height_col.number_input("Height (cm)", min_value=100.0, max_value=220.0, value=float(base_defaults["height"]), step=1.0)
                weight = weight_col.number_input("Weight (kg)", min_value=30.0, max_value=200.0, value=float(base_defaults["weight"]), step=0.5)
                bmi = calc_bmi(weight, height)
                st.metric("BMI (auto-calculated)", f"{bmi} · {bmi_category(bmi)}")
                smoke_opts = ["never", "former", "current", "not current", "ever", "No Info"]
                smoking_history = st.selectbox("Smoking History", smoke_opts, index=smoke_opts.index(base_defaults["smoking"]))
                hypertension = st.checkbox("Diagnosed with hypertension (high blood pressure)", value=bool(base_defaults["htn"]))
                heart_disease = st.checkbox("Diagnosed with heart disease", value=bool(base_defaults["hd"]))

        with col2:
            st.markdown("### 🧪 Clinical Test Vitals")
            with st.container(border=True):
                glucose = st.number_input("Blood Glucose Level (mg/dL)", min_value=70.0, max_value=300.0, value=float(base_defaults["glucose"]), step=1.0, help="Normal fasting range: 70–99 mg/dL")
                hba1c = st.number_input("HbA1c Level (%)", min_value=3.5, max_value=9.0, value=float(base_defaults["hba1c"]), step=0.1, format="%.1f", help="Average blood sugar over the last 2–3 months (Normal: below 5.7%)")
                blood_pressure = st.number_input("Systolic Blood Pressure (mmHg)", min_value=80.0, max_value=200.0, value=float(base_defaults["bp"]), step=1.0, help="Used for alerts, Cardio-Metabolic Index & diet plan (Normal: <120 mmHg)")
                cholesterol = st.number_input("Cholesterol Level (mg/dL)", min_value=100.0, max_value=350.0, value=float(base_defaults["chol"]), step=1.0, help="Used for alerts, Cardio-Metabolic Index & diet plan (Normal: <200 mg/dL)")

        if st.button("🩺 Analyze Patient Health Status", type="primary"):
            name = patient_name.strip().title()
            if not name:
                st.error("Please enter the patient name before analysis.")
                st.stop()

            values = {
                "gender": gender, "age": age, "hypertension": int(hypertension),
                "heart_disease": int(heart_disease), "smoking_history": smoking_history, "bmi": bmi,
                "hba1c": hba1c, "glucose": glucose, "blood_pressure": blood_pressure, "cholesterol": cholesterol,
            }
            input_df = pd.DataFrame([values])[feature_names]
            probability = float(model.predict_proba(input_df)[0][1])
            record = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "patient_name": name, "height_cm": height, "weight_kg": weight, **values,
                "risk_level": int(probability >= threshold),
                "risk_percentage": round(probability * 100, 1),
            }
            save_record(record)
            st.session_state["latest_analysis"] = record
            st.session_state["active_patient"] = name

        if "latest_analysis" in st.session_state:
            show_results(st.session_state["latest_analysis"], model, feature_names, threshold)

# ----------------- PAGE 2: HEALTH TRENDS -----------------
elif page == "📊 Health Trends":
    st.markdown('<h1 class="main-title">📈 Health Trends Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">View your personal reading-by-reading health history and trends.</p>', unsafe_allow_html=True)

    full_df = load_records()
    if full_df.empty:
        st.warning("No assessment logs found! Run an assessment on the 'Health Check' page first.")
    else:
        full_df["timestamp"] = pd.to_datetime(full_df["timestamp"])
        full_df["date"] = full_df["timestamp"].dt.date
        full_df["patient_name"] = full_df["patient_name"].fillna("Not recorded")

        # Agar patient abhi Health Check karke aaya hai, toh uska naam auto-fill rahega
        current_patient = st.session_state.get("active_patient", "")

        top_c1, top_c2 = st.columns([3, 1])
        entered_name = top_c1.text_input(
            "👤 Your Patient Name",
            value=current_patient,
            placeholder="Enter your name to view your records"
        ).strip().title()

        if current_patient and top_c2.button("🔄 Clear Patient"):
            st.session_state.pop("active_patient", None)
            st.rerun()

        if not entered_name:
            st.info("Enter your patient name above (or complete a check on **Health Check** first) to view your personal trends.")
        else:
            st.session_state["active_patient"] = entered_name
            history_df = full_df[full_df["patient_name"].str.lower() == entered_name.lower()].copy()

            if history_df.empty:
                st.warning(f"No records found for **{entered_name}**.")
            else:
                total_checks = len(history_df)
                high_risk_count = int((history_df["risk_level"] == 1).sum())
                healthy_count = int((history_df["risk_level"] == 0).sum())

                m_col1, m_col2, m_col3, m_col4 = st.columns(4)
                m_col1.metric("Your Total Checks", total_checks)
                m_col2.metric("At-Risk Flagged", high_risk_count, delta=f"{high_risk_count / total_checks * 100:.1f}%", delta_color="inverse")
                m_col3.metric("Low Risk Flagged", healthy_count, delta=f"{healthy_count / total_checks * 100:.1f}%")
                m_col4.metric("Your Avg Risk %", f"{history_df['risk_percentage'].mean():.1f}%")

                st.divider()
                st.markdown(f"### 📈 {entered_name}: Reading-by-Reading Trend")

                if total_checks < 2:
                    st.info("Only one check is recorded for you so far. Run at least two assessments to see a trend.")
                else:
                    trend = history_df.sort_values("timestamp").set_index("timestamp")
                    chart_col1, chart_col2 = st.columns(2, gap="large")
                    with chart_col1:
                        st.line_chart(trend[["glucose", "cholesterol", "blood_pressure"]], color=["#10b981", "#f59e0b", "#3b82f6"])
                    with chart_col2:
                        st.line_chart(trend[["risk_percentage"]], color="#d84b4b")

                    st.markdown("#### Latest check vs previous check")
                    latest, previous = trend.iloc[-1], trend.iloc[-2]
                    changes = [
                        ("Glucose", "glucose", "mg/dL", ".0f"),
                        ("HbA1c", "hba1c", "%", ".1f"),
                        ("Systolic BP", "blood_pressure", "mmHg", ".0f"),
                        ("Risk Probability", "risk_percentage", "%", ".1f"),
                    ]
                    for col, (label, key, unit, fmt) in zip(st.columns(4), changes):
                        col.metric(label, f"{latest[key]:{fmt}} {unit}",
                                   delta=f"{latest[key] - previous[key]:+.1f}", delta_color="inverse")

                st.markdown("### 📋 Your Assessment Log")
                log = history_df.copy()
                log["risk_level"] = log["risk_level"].map({0: "Low Risk", 1: "At Risk"})
                log = log[["timestamp", "patient_name", "age", "bmi", "glucose", "hba1c", "blood_pressure", "cholesterol", "risk_level", "risk_percentage"]]
                st.dataframe(log.sort_values("timestamp", ascending=False), hide_index=True)


# ----------------- PAGE 3: NUTRITION GUIDE -----------------
elif page == "🥗 Nutrition Guide":
    st.markdown('<h1 class="main-title">🥗 Tailored Diet and Nutrition Guidance</h1>', unsafe_allow_html=True)
    preference = st.radio("🍽️ Food preference", list(ALLOWED_TAGS), horizontal=True)

    if "latest_analysis" in st.session_state:
        a = st.session_state["latest_analysis"]
        st.markdown("<p class='subtitle'>Nutrition chart customized based on the patient's latest analyzed results.</p>", unsafe_allow_html=True)

        st.markdown(f"### 🔎 Patient Health Profile: {a['patient_name']}")
        profile = [("Blood Glucose", f"{a['glucose']:.0f} mg/dL"), ("HbA1c", f"{a['hba1c']:.1f} %"),
                   ("Systolic BP", f"{a['blood_pressure']:.0f} mmHg"), ("Cholesterol", f"{a['cholesterol']:.0f} mg/dL"),
                   (f"BMI · {bmi_category(a['bmi'])}", f"{a['bmi']}")]
        for col, (label, value) in zip(st.columns(5), profile):
            col.metric(label, value)

        st.markdown("### 🔥 Daily Calorie Estimate")
        sex_col, activity_col = st.columns(2)
        sex = sex_col.selectbox("Sex (for the calorie formula)", ["Female", "Male"], index=int(a["gender"] == "Male"))
        activity = activity_col.selectbox("Activity level", list(ACTIVITY))
        bmr, maintenance, target = calorie_plan(sex, a["age"], a["weight_kg"], a["height_cm"], activity, a["bmi"])
        for col, (label, value) in zip(st.columns(3), [("BMR", bmr), ("Maintenance Calories", maintenance), ("Daily Target", target)]):
            col.metric(label, f"{value} kcal")
        st.caption(f"Approx. split: Breakfast {round(target * .25)} kcal · Lunch {round(target * .35)} kcal · "
                   f"Dinner {round(target * .30)} kcal · Snacks {round(target * .10)} kcal. "
                   "Estimated with the Mifflin-St Jeor formula (500 kcal deficit when BMI is high). Please confirm with a dietitian.")

        st.markdown("---")
        st.markdown("## 🍽️ Your Personalized Diet Guide")
        flagged = {
            "glucose": a["glucose"] > THRESHOLDS["glucose"] or a["hba1c"] >= THRESHOLDS["hba1c"],
            "blood_pressure": a["blood_pressure"] > THRESHOLDS["blood_pressure"],
            "cholesterol": a["cholesterol"] > THRESHOLDS["cholesterol"],
            "bmi": a["bmi"] > THRESHOLDS["bmi"],
        }
        for key, is_flagged in flagged.items():
            if is_flagged:
                title, meals = DIETS[key]
                with st.expander(title, expanded=True):
                    render_meals(meals, preference)

        if not any(flagged.values()):
            st.success("🎉 All your vitals are in the normal range! Here is your daily wellness maintenance diet:")
            render_meals(WELLNESS_DIET, preference)

        st.markdown("---")
        st.markdown("## 🍱 More Diet Options")
        st.caption("Choose alternatives that suit your preferences and any food restrictions. Portion sizes and calories are approximate.")
        render_meals(MORE_OPTIONS, preference)

    else:
        st.markdown("<p class='subtitle'>No patient analysis found for the current session. Go to <b>Health Check</b> first to get a personalized diet card, or read the general wellness chart below.</p>", unsafe_allow_html=True)
        st.markdown("### 🥦 General Balanced Wellness Diet Chart")
        render_meals(GENERAL_DIET, preference)
        # ----------------- INTERACTIVE GLYCEMIC LOAD & MEAL SWAP CALCULATOR -----------------
    st.markdown("---")
    st.markdown("## 🧮 Interactive Glycemic Load & Meal Swap Calculator")
    st.caption(
        "Build a sample meal below to inspect its total Calories, Protein, Fiber, and Glycemic Load (GL), "
        "and see smart low-GI swaps."
    )

    allowed_tags = ALLOWED_TAGS[preference]
    available_foods = [name for name, meta in MEAL_SWAP_DB.items() if meta[4] in allowed_tags]
    default_picks = [
        f for f in ["2 White Wheat Rotis (Medium)", "1 Bowl Yellow Dal Tadka", "1 Bowl Fresh Cucumber-Tomato Salad"]
        if f in available_foods
    ]

    with st.container(border=True):
        selected_items = st.multiselect(
            "Select items in your plate/meal:",
            options=available_foods,
            default=default_picks,
            key="meal_swap_selector",
        )

        if not selected_items:
            st.info("Select one or more food items above to calculate meal nutrition and glycemic impact.")
        else:
            total_kcal = sum(MEAL_SWAP_DB[item][0] for item in selected_items)
            total_prot = sum(MEAL_SWAP_DB[item][1] for item in selected_items)
            total_fiber = sum(MEAL_SWAP_DB[item][2] for item in selected_items)
            total_gl = sum(MEAL_SWAP_DB[item][3] for item in selected_items)

            if total_gl <= 10:
                gl_label, gl_color = "Low Glycemic Load (Ideal)", "normal"
            elif total_gl <= 19:
                gl_label, gl_color = "Medium Glycemic Load", "off"
            else:
                gl_label, gl_color = "High Glycemic Load (Spike Risk)", "inverse"

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Meal Calories", f"{total_kcal} kcal")
            c2.metric("Protein", f"{total_prot:.1f} g")
            c3.metric("Dietary Fiber", f"{total_fiber:.1f} g")
            c4.metric("Total Glycemic Load", f"{total_gl}", delta=gl_label, delta_color=gl_color)

            # Show per-item breakdown & smart swap suggestions
            st.markdown("#### 💡 Smart Low-GI Swap Recommendations")
            for item in selected_items:
                kcal, prot, fib, gl, _, tip = MEAL_SWAP_DB[item]
                badge = "🔴 High GL" if gl >= 18 else ("🟡 Moderate GL" if gl >= 10 else "🟢 Low GL")
                st.markdown(f"- **{item}** ({kcal} kcal · GL: **{gl}** [{badge}]) — *{tip}*")