import streamlit as st
import pandas as pd
import joblib
import plotly.express as px

# 1. Page Configuration
st.set_page_config(
    page_title="Batch Scoring | EduPulse Analytics",
    page_icon="📂",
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
    .kpi-mini {
        background-color: #0F172A;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        text-align: center;
    }
    .kpi-mini-label {
        font-size: 0.8rem;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .kpi-mini-val {
        font-size: 1.7rem;
        font-weight: 700;
        color: #F8FAFC;
        margin-top: 0.2rem;
    }
</style>
""", unsafe_allow_html=True)

# 3. Load Models & Sample Template
@st.cache_resource
def load_models():
    enrollment = joblib.load("models/enrollment_model.pkl")
    midterm = joblib.load("models/midterm_model.pkl")
    return enrollment, midterm

@st.cache_data
def get_sample_csv():
    df = pd.read_csv("data/student-mat.csv", sep=";")
    sample = df.drop(columns=["G3"]).head(25)
    return sample.to_csv(index=False).encode("utf-8")

enrollment_art, midterm_art = load_models()

# 4. Hero Header
st.markdown("""
<div class="hero-banner">
    <div class="hero-title">📂 Batch Cohort Risk Scoring & Intervention Export</div>
    <div class="hero-subtitle">
        Upload a class roster CSV to automatically score every student, prioritize counselor outreach, and export an actionable intervention report.
    </div>
</div>
""", unsafe_allow_html=True)

# 5. Upload & Template Section
st.markdown('<div class="panel-box">', unsafe_allow_html=True)
col_up, col_dl = st.columns([2, 1])

with col_up:
    st.subheader("1️⃣ Upload Student Roster (CSV)")
    uploaded_file = st.file_uploader(
        "Upload comma-separated or semicolon-separated CSV file",
        type=["csv"]
    )

with col_dl:
    st.subheader("2️⃣ Need a Test File?")
    st.caption("Download a 25-student sample roster formatted for instant testing:")
    st.download_button(
        label="⬇️ Download Sample Roster CSV",
        data=get_sample_csv(),
        file_name="sample_student_roster.csv",
        mime="text/csv",
        use_container_width=True
    )

st.markdown('</div>', unsafe_allow_html=True)

# 6. Process Uploaded File
if uploaded_file is not None:
    try:
        # Handle both comma and semicolon delimiters smoothly
        raw_df = pd.read_csv(uploaded_file, sep=None, engine="python")
    except Exception as e:
        st.error(f"Could not read CSV file: {e}")
        st.stop()

    has_midterm_cols = {"G1", "G2"}.issubset(raw_df.columns)
    active_art = midterm_art if has_midterm_cols else enrollment_art
    model_used = "Stage 2: Mid-Semester Model (Includes G1 & G2)" if has_midterm_cols else "Stage 1: Day-One Enrollment Model"

    required_features = active_art["features"]
    missing_cols = [col for col in required_features if col not in raw_df.columns]

    if missing_cols:
        st.error(f"⚠️ Uploaded CSV is missing required columns: {', '.join(missing_cols)}")
        st.stop()

    # Run Batch Predictions
    pipeline = active_art["pipeline"]
    probs = pipeline.predict_proba(raw_df[required_features])[:, 1] * 100

    results_df = raw_df.copy()
    results_df.insert(0, "Student_ID", [f"STU-{1001 + i}" for i in range(len(results_df))])
    results_df["Failure_Risk_%"] = probs.round(1)

    def assign_tier(p):
        if p >= 50:
            return "🚨 High Risk"
        elif p >= 30:
            return "⚠️ Moderate Risk"
        return "✅ On-Track"

    def assign_action(p):
        if p >= 50:
            return "Immediate Advisor Meeting + Tutoring"
        elif p >= 30:
            return "Bi-Weekly Attendance & Grade Check"
        return "Standard Monitoring"

    results_df["Risk_Tier"] = results_df["Failure_Risk_%"].apply(assign_tier)
    results_df["Recommended_Action"] = results_df["Failure_Risk_%"].apply(assign_action)

    # Sort highest risk first
    results_df = results_df.sort_values("Failure_Risk_%", ascending=False).reset_index(drop=True)

    # Summary KPIs
    st.markdown('<div class="panel-box">', unsafe_allow_html=True)
    st.success(f"✅ Scored **{len(results_df)} students** using **{model_used}**")

    high_cnt = (results_df["Failure_Risk_%"] >= 50).sum()
    mod_cnt = ((results_df["Failure_Risk_%"] >= 30) & (results_df["Failure_Risk_%"] < 50)).sum()
    safe_cnt = (results_df["Failure_Risk_%"] < 30).sum()

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f'<div class="kpi-mini"><div class="kpi-mini-label">Total Scored</div><div class="kpi-mini-val">{len(results_df)}</div></div>', unsafe_allow_html=True)
    k2.markdown(f'<div class="kpi-mini"><div class="kpi-mini-label">🚨 High Risk</div><div class="kpi-mini-val" style="color:#FB7185;">{high_cnt}</div></div>', unsafe_allow_html=True)
    k3.markdown(f'<div class="kpi-mini"><div class="kpi-mini-label">⚠️ Moderate Risk</div><div class="kpi-mini-val" style="color:#FBBF24;">{mod_cnt}</div></div>', unsafe_allow_html=True)
    k4.markdown(f'<div class="kpi-mini"><div class="kpi-mini-label">✅ On-Track</div><div class="kpi-mini-val" style="color:#34D399;">{safe_cnt}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Priority Table & Export Button
    display_cols = ["Student_ID", "Risk_Tier", "Failure_Risk_%", "Recommended_Action", "failures", "absences", "studytime"]
    if has_midterm_cols:
        display_cols.extend(["G1", "G2"])

    st.subheader("📋 Prioritized Student Intervention Roster")
    st.dataframe(results_df[display_cols], use_container_width=True, hide_index=True)

    csv_export = results_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download Full Intervention Report (CSV)",
        data=csv_export,
        file_name="student_intervention_report.csv",
        mime="text/csv"
    )
    st.markdown('</div>', unsafe_allow_html=True)
else:
    st.info("👆 Click **Download Sample Roster CSV** above and upload it back here to see the batch risk engine in action.")
