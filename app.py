import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 1. Page Configuration
st.set_page_config(
    page_title="EduPulse | Student Risk Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Custom CSS for Modern UI Cards, Hero Banner & Typography
st.markdown("""
<style>
    /* Clean top padding */
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2rem;
    }
    /* Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, #1E293B 0%, #312E81 100%);
        padding: 1.8rem 2rem;
        border-radius: 16px;
        border: 1px solid rgba(99, 102, 241, 0.3);
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 700;
        color: #F8FAFC;
        margin: 0 0 0.4rem 0;
    }
    .hero-subtitle {
        font-size: 1rem;
        color: #CBD5E1;
        margin: 0;
    }
    /* Custom KPI Cards */
    .kpi-card {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 1.2rem 1.4rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-3px);
        border-color: #6366F1;
    }
    .kpi-label {
        font-size: 0.85rem;
        font-weight: 600;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.4rem;
    }
    .kpi-value {
        font-size: 1.9rem;
        font-weight: 700;
        color: #F8FAFC;
        margin: 0;
    }
    .kpi-badge-good {
        display: inline-block;
        margin-top: 0.4rem;
        padding: 0.15rem 0.6rem;
        font-size: 0.78rem;
        font-weight: 600;
        border-radius: 999px;
        background-color: rgba(16, 185, 129, 0.15);
        color: #34D399;
    }
    .kpi-badge-risk {
        display: inline-block;
        margin-top: 0.4rem;
        padding: 0.15rem 0.6rem;
        font-size: 0.78rem;
        font-weight: 600;
        border-radius: 999px;
        background-color: rgba(244, 63, 94, 0.15);
        color: #FB7185;
    }
    /* Chart Container Styling */
    .chart-box {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 1rem 1.2rem 0.5rem 1.2rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# 3. Load & Cache Data
@st.cache_data
def load_data():
    df = pd.read_csv("data/student-mat.csv", sep=";")
    df["Status"] = df["G3"].apply(lambda x: "At-Risk (<10)" if x < 10 else "On-Track (≥10)")
    df["School_Name"] = df["school"].map({"GP": "Gabriel Pereira (GP)", "MS": "Mousinho da Silveira (MS)"})
    df["Study_Hours"] = df["studytime"].map({
        1: "< 2 hrs/week",
        2: "2–5 hrs/week",
        3: "5–10 hrs/week",
        4: "> 10 hrs/week"
    })
    return df

df = load_data()

# 4. Sidebar Filters
st.sidebar.markdown("## 🎓 EduPulse Analytics")
st.sidebar.caption("Early Academic Risk Intelligence")
st.sidebar.divider()
st.sidebar.subheader("🔍 Filter Student Cohort")

selected_schools = st.sidebar.multiselect(
    "Campus / School",
    options=df["School_Name"].unique(),
    default=df["School_Name"].unique()
)
selected_sex = st.sidebar.multiselect(
    "Gender",
    options=df["sex"].unique(),
    default=df["sex"].unique()
)
selected_study = st.sidebar.multiselect(
    "Weekly Study Commitment",
    options=df["Study_Hours"].unique(),
    default=df["Study_Hours"].unique()
)

filtered_df = df[
    (df["School_Name"].isin(selected_schools)) &
    (df["sex"].isin(selected_sex)) &
    (df["Study_Hours"].isin(selected_study))
]

# 5. Hero Banner
st.markdown("""
<div class="hero-banner">
    <div class="hero-title">🎓 Student Performance & Early Risk Analytics</div>
    <div class="hero-subtitle">
        Executive intelligence dashboard monitoring academic trajectories and flagging at-risk students (Final Grade &lt; 10) for proactive intervention.
    </div>
</div>
""", unsafe_allow_html=True)

if filtered_df.empty:
    st.warning("⚠️ No students match the selected filter criteria. Adjust your sidebar filters to view analytics.")
    st.stop()

# 6. Styled KPI Cards
total_students = len(filtered_df)
at_risk_count = (filtered_df["G3"] < 10).sum()
on_track_count = total_students - at_risk_count
at_risk_pct = (at_risk_count / total_students) * 100
pass_rate = 100 - at_risk_pct
avg_grade = filtered_df["G3"].mean()
avg_absences = filtered_df["absences"].mean()

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">👥 Active Cohort</div>
        <div class="kpi-value">{total_students}</div>
        <span class="kpi-badge-good">100% Tracked</span>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">📈 Avg Final Grade</div>
        <div class="kpi-value">{avg_grade:.1f} <span style="font-size:1rem;color:#94A3B8;">/ 20</span></div>
        <span class="kpi-badge-good">{pass_rate:.1f}% Pass Rate</span>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">🚨 At-Risk Flagged</div>
        <div class="kpi-value">{at_risk_count}</div>
        <span class="kpi-badge-risk">{at_risk_pct:.1f}% of Cohort</span>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">📅 Avg Absences</div>
        <div class="kpi-value">{avg_absences:.1f} <span style="font-size:1rem;color:#94A3B8;">days</span></div>
        <span class="kpi-badge-risk">Attendance Metric</span>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# 7. Interactive Charts Row 1
col_left, col_right = st.columns([1.8, 1])

with col_left:
    st.markdown('<div class="chart-box">', unsafe_allow_html=True)
    st.subheader("📊 Final Grade (G3) Distribution")
    fig_hist = px.histogram(
        filtered_df,
        x="G3",
        color="Status",
        nbins=20,
        barmode="overlay",
        color_discrete_map={"On-Track (≥10)": "#38BDF8", "At-Risk (<10)": "#F43F5E"},
        labels={"G3": "Final Grade (0–20 Scale)", "count": "Students"}
    )
    fig_hist.add_vline(
        x=9.5,
        line_dash="dash",
        line_color="#FBBF24",
        annotation_text="Pass Threshold (10)",
        annotation_font_color="#FBBF24"
    )
    fig_hist.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E2E8F0",
        margin=dict(t=15, b=15, l=10, r=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title_text=""),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="rgba(148, 163, 184, 0.15)")
    )
    st.plotly_chart(fig_hist, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col_right:
    st.markdown('<div class="chart-box">', unsafe_allow_html=True)
    st.subheader("🎯 Cohort Risk Split")
    fig_pie = px.pie(
        filtered_df,
        names="Status",
        hole=0.62,
        color="Status",
        color_discrete_map={"On-Track (≥10)": "#38BDF8", "At-Risk (<10)": "#F43F5E"}
    )
    fig_pie.update_traces(
        textposition="outside",
        textinfo="percent+label",
        marker=dict(line=dict(color="#1E293B", width=3))
    )
    fig_pie.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E2E8F0",
        showlegend=False,
        margin=dict(t=25, b=25, l=10, r=10),
        annotations=[dict(text=f"<b>{total_students}</b><br>Students", x=0.5, y=0.5, font_size=16, showarrow=False, font_color="#F8FAFC")]
    )
    st.plotly_chart(fig_pie, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# 8. Interactive Charts Row 2: Term-by-Term Grade Trajectory
st.markdown('<div class="chart-box">', unsafe_allow_html=True)
st.subheader("📉 Academic Trajectory Across Terms (Period 1 → Period 2 → Final Grade)")

traj_df = filtered_df.groupby("Status")[["G1", "G2", "G3"]].mean().reset_index()
traj_melted = traj_df.melt(id_vars="Status", var_name="Term", value_name="Average Grade")
traj_melted["Term"] = traj_melted["Term"].map({
    "G1": "Period 1 (G1)",
    "G2": "Period 2 (G2)",
    "G3": "Final Exam (G3)"
})

fig_line = px.line(
    traj_melted,
    x="Term",
    y="Average Grade",
    color="Status",
    markers=True,
    color_discrete_map={"On-Track (≥10)": "#38BDF8", "At-Risk (<10)": "#F43F5E"}
)
fig_line.update_traces(line=dict(width=4), marker=dict(size=10))
fig_line.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#E2E8F0",
    height=300,
    margin=dict(t=15, b=15, l=10, r=10),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title_text=""),
    xaxis=dict(showgrid=False, title=""),
    yaxis=dict(gridcolor="rgba(148, 163, 184, 0.15)", range=[0, 16])
)
st.plotly_chart(fig_line, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# 9. Clean Data Table Expander
with st.expander("📋 Explore Filtered Student Roster"):
    st.dataframe(
        filtered_df[["School_Name", "sex", "age", "Study_Hours", "failures", "absences", "G1", "G2", "G3", "Status"]],
        use_container_width=True,
        hide_index=True
    )
