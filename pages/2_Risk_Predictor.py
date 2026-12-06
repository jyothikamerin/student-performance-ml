import streamlit as st
import pandas as pd
import joblib
import plotly.graph_objects as go
import plotly.express as px

# 1. Page Configuration
st.set_page_config(
    page_title="Risk Predictor | EduPulse Analytics",
    page_icon="🤖",
    layout="wide"
)

# 2. Custom CSS
st.markdown("""
<style>
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2rem;
    }
    .hero-banner {
        background: linear-gradient(135deg, #1E293B 0%, #312E81 100%);
        padding: 1.6rem 2rem;
        border-radius: 16px;
        border: 1px solid rgba(99, 102, 241, 0.3);
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    }
    .hero-title {
        font-size: 1.85rem;
        font-weight: 700;
        color: #F8FAFC;
        margin: 0 0 0.3rem 0;
    }
    .hero-subtitle {
        font-size: 0.98rem;
        color: #CBD5E1;
        margin: 0;
    }
    .panel-box {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 1.3rem 1.5rem;
        margin-bottom: 1.2rem;
    }
    .alert-high {
        background-color: rgba(244, 63, 94, 0.15);
        border: 1px solid #F43F5E;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        color: #FECDD3;
    }
    .alert-low {
        background-color: rgba(16, 185, 129, 0.15);
        border: 1px solid #10B981;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        color: #A7F3D0;
    }
</style>
""", unsafe_allow_html=True)

# 3. Load Trained Models
@st.cache_resource
def load_models():
    enrollment = joblib.load("models/enrollment_model.pkl")
    midterm = joblib.load("models/midterm_model.pkl")
    return enrollment, midterm

enrollment_art, midterm_art = load_models()

# 4. Hero Header
st.markdown("""
<div class="hero-banner">
    <div class="hero-title">🤖 Live "At-Risk" Student Simulator</div>
    <div class="hero-subtitle">
        Simulate student profiles in real time using Random Forest classification to estimate failure probability and plan early interventions.
    </div>
</div>
""", unsafe_allow_html=True)

# 5. Model Stage Selector
st.markdown('<div class="panel-box">', unsafe_allow_html=True)
model_stage = st.radio(
    "Select Prediction Stage:",
    options=[
        "Stage 1: Day-One Enrollment (No Term Grades Yet)",
        "Stage 2: Mid-Semester Check-In (Includes Period 1 & 2 Grades)"
    ],
    horizontal=True
)
is_midterm = "Stage 2" in model_stage
st.markdown('</div>', unsafe_allow_html=True)

# 6. Two-Column Layout: Inputs (Left) vs. Prediction & Gauge (Right)
col_inputs, col_results = st.columns([1.25, 1])

with col_inputs:
    st.markdown('<div class="panel-box">', unsafe_allow_html=True)
    st.subheader("📝 Student Profile Inputs")

    c1, c2 = st.columns(2)
    with c1:
        failures = st.slider("Past Class Failures", 0, 4, 0)
        absences = st.slider("Total School Absences (Days)", 0, 75, 4)
        studytime = st.selectbox(
            "Weekly Study Time",
            options=[1, 2, 3, 4],
            index=1,
            format_func=lambda x: {1: "< 2 hrs", 2: "2–5 hrs", 3: "5–10 hrs", 4: "> 10 hrs"}[x]
        )
        goout = st.slider("Going Out with Friends (1=Low, 5=High)", 1, 5, 3)
        age = st.slider("Student Age", 15, 22, 17)

    with c2:
        higher = st.selectbox("Wants Higher Education?", ["yes", "no"], index=0)
        famsup = st.selectbox("Family Educational Support?", ["yes", "no"], index=0)
        schoolsup = st.selectbox("Extra School Support?", ["yes", "no"], index=1)
        medu = st.selectbox(
            "Mother's Education",
            options=[0, 1, 2, 3, 4],
            index=3,
            format_func=lambda x: {0: "None", 1: "Primary", 2: "Middle", 3: "Secondary", 4: "Higher Ed"}[x]
        )
        internet = st.selectbox("Home Internet Access?", ["yes", "no"], index=0)

    # Optional Mid-Semester Grades
    if is_midterm:
        st.divider()
        st.markdown("**📊 Mid-Semester Term Grades (0–20 Scale)**")
        g_col1, g_col2 = st.columns(2)
        with g_col1:
            g1 = st.slider("Period 1 Grade (G1)", 0, 20, 11)
        with g_col2:
            g2 = st.slider("Period 2 Grade (G2)", 0, 20, 11)
    else:
        g1, g2 = 11, 11

    st.markdown('</div>', unsafe_allow_html=True)

# 7. Build Input DataFrame & Run Prediction
input_data = {
    "school": "GP",
    "sex": "F",
    "age": age,
    "address": "U",
    "famsize": "GT3",
    "Pstatus": "T",
    "Medu": medu,
    "Fedu": medu,
    "studytime": studytime,
    "failures": failures,
    "schoolsup": schoolsup,
    "famsup": famsup,
    "paid": "no",
    "activities": "yes",
    "higher": higher,
    "internet": internet,
    "romantic": "no",
    "famrel": 4,
    "freetime": 3,
    "goout": goout,
    "health": 4,
    "absences": absences,
    "G1": g1,
    "G2": g2
}

active_artifact = midterm_art if is_midterm else enrollment_art
pipeline = active_artifact["pipeline"]
features = active_artifact["features"]

input_df = pd.DataFrame([input_data])[features]
risk_prob = pipeline.predict_proba(input_df)[0][1] * 100

with col_results:
    st.markdown('<div class="panel-box">', unsafe_allow_html=True)
    st.subheader("🎯 Risk Assessment Output")

    # Plotly Gauge Chart
    gauge_color = "#F43F5E" if risk_prob >= 50 else ("#FBBF24" if risk_prob >= 30 else "#10B981")
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=risk_prob,
        number={"suffix": "%", "font": {"size": 42, "color": "#F8FAFC"}},
        title={"text": "Probability of Failing (G3 < 10)", "font": {"size": 15, "color": "#94A3B8"}},
        gauge={
            "axis": {"range": list((0, 100)), "tickcolor": "#64748B"},
            "bar": {"color": gauge_color},
            "bgcolor": "#0F172A",
            "borderwidth": 2,
            "bordercolor": "#334155",
            "steps": [
                {"range": list((0, 30)), "color": "rgba(16, 185, 129, 0.15)"},
                {"range": list((30, 50)), "color": "rgba(251, 191, 36, 0.15)"},
                {"range": list((50, 100)), "color": "rgba(244, 63, 94, 0.15)"}
            ],
            "threshold": {
                "line": {"color": "#F8FAFC", "width": 3},
                "thickness": 0.75,
                "value": 50
            }
        }
    ))
    fig_gauge.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#F8FAFC",
        height=270,
        margin=dict(t=40, b=10, l=20, r=20)
    )
    st.plotly_chart(fig_gauge, use_container_width=True)

    # Actionable Recommendation Callout
    if risk_prob >= 50:
        st.markdown(f"""
        <div class="alert-high">
            <strong>🚨 HIGH RISK FLAGGED ({risk_prob:.1f}%):</strong> Recommend immediate academic advisor check-in, structured tutoring, and attendance monitoring.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="alert-low">
            <strong>✅ ON-TRACK ({risk_prob:.1f}% Risk):</strong> Student shows low failure probability. Continue standard periodic progress checks.
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# 8. Global Feature Importance Chart (Model Explainability)
st.markdown('<div class="panel-box">', unsafe_allow_html=True)
st.subheader("🧠 Top Model Drivers (What Influences This Prediction Most?)")

rf_model = pipeline.named_steps["classifier"]
preprocessor = pipeline.named_steps["preprocessor"]
feature_names = preprocessor.get_feature_names_out()
clean_names = [name.split("__")[-1] for name in feature_names]

imp_df = pd.DataFrame({
    "Feature": clean_names,
    "Importance": rf_model.feature_importances_
}).sort_values("Importance", ascending=False).head(8).sort_values("Importance", ascending=True)

fig_imp = px.bar(
    imp_df,
    x="Importance",
    y="Feature",
    orientation="h",
    color="Importance",
    color_continuous_scale="Purples"
)
fig_imp.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#E2E8F0",
    height=300,
    showlegend=False,
    coloraxis_showscale=False,
    margin=dict(t=10, b=10, l=10, r=10),
    xaxis=dict(gridcolor="rgba(148, 163, 184, 0.15)", title="Relative Feature Importance"),
    yaxis=dict(title="")
)
st.plotly_chart(fig_imp, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)
