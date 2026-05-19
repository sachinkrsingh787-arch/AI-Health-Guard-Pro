import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import datetime
import time
import pyttsx3
import pyttsx3

# -------- VOICE FUNCTION --------
def speak(text):
    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    except:
        pass
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from fpdf import FPDF

# ---------------- DATABASE ----------------
conn = sqlite3.connect("health_app.db", check_same_thread=False)
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS history(
id INTEGER PRIMARY KEY AUTOINCREMENT,
date TEXT,
test_type TEXT,
score TEXT,
result TEXT
)
''')
conn.commit()
# -------- DARK MODE --------

if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False

mode = st.sidebar.toggle("🌙 Toggle Dark Mode")

if mode:
    st.markdown("""
    <style>

    .stApp {
        background: linear-gradient(to right, #000814, #001d3d);
        color: white;
    }

    section[data-testid="stSidebar"] {
        background-color: #0d1b2a;
    }

    h1, h2, h3, h4, h5, h6, p, label, div, span {
        color: white !important;
    }

    .stTextInput input,
    .stNumberInput input {
        background-color: #1b263b !important;
        color: white !important;
        border-radius: 10px;
    }

    div[data-baseweb="select"] {
        background-color: #1b263b !important;
        color: white !important;
        border-radius: 10px;
    }

    div[data-baseweb="select"] * {
        color: white !important;
    }

    .stCheckbox label {
        color: white !important;
    }

    .stRadio label {
        color: white !important;
    }

    .stButton>button {
        background: linear-gradient(90deg, #ff4b4b, #ff6b6b);
        color: white !important;
        border-radius: 12px;
        border: none;
        font-weight: bold;
        padding: 10px 20px;
    }

    .stDownloadButton button {
        background: #00b4d8 !important;
        color: white !important;
        border-radius: 10px;
    }

    .stSuccess {
        background-color: #0f5132 !important;
        color: white !important;
    }

    .stError {
        background-color: #5c1a1a !important;
        color: white !important;
    }

    [data-testid="stMetricValue"] {
        color: #00ffcc !important;
    }

    </style>
    """, unsafe_allow_html=True)

# ---------------- PDF FUNCTION ----------------
def generate_pdf(test_name, score, result):
    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Arial", 'B', 18)
    pdf.cell(200, 10, txt="AI Health Guard Pro Report", ln=True, align='C')

    pdf.ln(10)

    pdf.set_font("Arial", size=12)

    pdf.cell(200, 10, txt=f"Date: {datetime.datetime.now()}", ln=True)
    pdf.cell(200, 10, txt=f"Test Name: {test_name}", ln=True)
    pdf.cell(200, 10, txt=f"Risk Score: {score}", ln=True)
    pdf.cell(200, 10, txt=f"Result: {result}", ln=True)

    pdf.ln(10)

    pdf.multi_cell(
        0,
        10,
        txt="Disclaimer: This is an AI generated report. Please consult a doctor for professional medical advice."
    )

    filename = f"{test_name}_report.pdf"
    pdf.output(filename)

    return filename

# ---------------- LOGIN ----------------
if 'login' not in st.session_state:
    st.session_state.login = False

if st.session_state.login == False:

    st.title("🔐 AI Health Guard Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        if username == "admin" and password == "admin":
            st.success("Login Successful")
            st.session_state.login = True
            st.rerun()
        else:
            st.error("Wrong Username or Password")

    st.stop()

# ---------------- SIDEBAR ----------------
st.sidebar.markdown("## ⚙ Settings")

if st.sidebar.button("🌙 Toggle Dark Mode"):
    st.session_state.dark_mode = not st.session_state.dark_mode

if st.session_state.dark_mode:
    st.markdown("""
    <style>
    .stApp {
        background-color: #0e1117;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)
menu = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home",
        "🎗 Cancer Prediction",
        "🍬 Diabetes Check",
        "❤️ Heart Health",
        "⚖ BMI Calculator",
        "📜 History"
    ]
)

# ---------------- HOME ----------------
if menu == "🏠 Home":

    st.title("🏥 AI Health Guard Pro")

    st.markdown("""
    <div class="box">
    <h3>Welcome to AI Health Guard Pro</h3>
    <p>This AI system helps you check:</p>

    ✅ Cancer Risk  
    ✅ Diabetes Risk  
    ✅ Heart Health  
    ✅ BMI Status  
    ✅ PDF Reports  
    ✅ History Tracking
    </div>
    """, unsafe_allow_html=True)

# ---------------- CANCER ----------------
elif menu == "🎗 Cancer Prediction":

    st.title("🎗 Breast Cancer Prediction")

    data = load_breast_cancer()

    X = pd.DataFrame(data.data, columns=data.feature_names)
    y = data.target

    model = RandomForestClassifier()
    model.fit(X, y)

    mean_radius = st.slider("Mean Radius", 5.0, 30.0, 15.0)
    mean_texture = st.slider("Mean Texture", 10.0, 40.0, 20.0)

    mean_perimeter = mean_radius * 6.28
    mean_area = 3.14 * mean_radius * mean_radius

    input_data = [mean_radius, mean_texture, mean_perimeter, mean_area]

    remain = [X[col].mean() for col in X.columns[4:]]

    final_input = input_data + remain

    if st.button("Analyze Cancer Risk"):

        pred = model.predict([final_input])
        prob = model.predict_proba([final_input])

        risk = int(prob[0][0] * 100)

        st.metric("Risk Score", f"{risk}%")

        if pred[0] == 0:
            result = "HIGH RISK"
            st.error("⚠ HIGH RISK DETECTED")
        else:
            result = "HEALTHY"
            st.success("✅ HEALTHY")

        c.execute(
            "INSERT INTO history(date,test_type,score,result) VALUES(?,?,?,?)",
            (
                str(datetime.datetime.now()),
                "Cancer",
                f"{risk}%",
                result
            )
        )

        conn.commit()

        pdf = generate_pdf("Cancer", f"{risk}%", result)

        with open(pdf, "rb") as file:
            st.download_button(
                "📥 Download Report",
                file,
                file_name=pdf
            )

# ---------------- DIABETES ----------------
elif menu == "🍬 Diabetes Check":

    st.title("🍬 Diabetes Risk Check")

    glucose = st.number_input("Glucose", 50, 300, 100)
    bp = st.number_input("Blood Pressure", 50, 200, 80)
    age = st.number_input("Age", 1, 100, 25)
    bmi = st.slider("BMI", 10.0, 50.0, 22.0)

    if st.button("Check Diabetes Risk"):

        score = 0

        if glucose >= 140:
            score += 50
        elif glucose >= 120:
            score += 20

        if bp >= 90:
            score += 20

        if bmi >= 25:
            score += 20

        if age >= 45:
            score += 10

        st.metric("Risk Score", f"{score}%")

        if score >= 50:
            result = "HIGH RISK"
            st.error("⚠ HIGH DIABETES RISK")
        elif score >= 30:
            result = "MODERATE RISK"
            st.warning("⚠ MODERATE RISK")
        else:
            result = "HEALTHY"
            st.success("✅ HEALTHY")

        c.execute(
            "INSERT INTO history(date,test_type,score,result) VALUES(?,?,?,?)",
            (
                str(datetime.datetime.now()),
                "Diabetes",
                f"{score}%",
                result
            )
        )

        conn.commit()

        pdf = generate_pdf("Diabetes", f"{score}%", result)

        with open(pdf, "rb") as file:
            st.download_button(
                "📥 Download Report",
                file,
                file_name=pdf
            )

# ---------------- HEART ----------------
elif menu == "❤️ Heart Health":

    st.title("❤️ Heart Health Check")

    chest_pain = st.selectbox(
        "Chest Pain",
        ["No", "Mild", "Severe"]
    )

    cholesterol = st.slider("Cholesterol", 100, 400, 180)

    exercise_pain = st.checkbox("Pain During Exercise")

    if st.button("Analyze Heart Health"):

        risk = 10

        if chest_pain == "Severe":
            risk += 40

        if cholesterol > 240:
            risk += 30

        if exercise_pain:
            risk += 20

        st.metric("Heart Risk", f"{risk}%")

        if risk > 40:
            result = "HIGH RISK"
            st.error("⚠ HEART RISK DETECTED")
            speak("Warning high risk detected")
        else:
            result = "HEALTHY"
            st.success("✅ HEALTHY")
        speak("Health status healthy")
        c.execute(
            "INSERT INTO history(date,test_type,score,result) VALUES(?,?,?,?)",
            (
                str(datetime.datetime.now()),
                "Heart",
                f"{risk}%",
                result
            )
        )

        conn.commit()

        pdf = generate_pdf("Heart", f"{risk}%", result)

        with open(pdf, "rb") as file:
            st.download_button(
                "📥 Download Report",
                file,
                file_name=pdf
            )

# ---------------- BMI ----------------
elif menu == "⚖ BMI Calculator":

    st.title("⚖ BMI Calculator")

    weight = st.number_input("Weight (kg)", 20, 200, 60)
    height = st.number_input("Height (meters)", 1.0, 2.5, 1.7)

    if st.button("Calculate BMI"):

        bmi = weight / (height * height)

        st.metric("Your BMI", f"{bmi:.2f}")

        if bmi < 18.5:
            st.warning("Underweight")
        elif bmi < 25:
            st.success("Normal")
        elif bmi < 30:
            st.warning("Overweight")
        else:
            st.error("Obese")

# ---------------- HISTORY ----------------
elif menu == "📜 History":

    st.title("📜 Patient History")

    df = pd.read_sql_query(
        "SELECT * FROM history",
        conn
    )

    st.dataframe(df)

    if st.button("Clear History"):

        c.execute("DELETE FROM history")
        conn.commit()

        st.success("History Cleared")