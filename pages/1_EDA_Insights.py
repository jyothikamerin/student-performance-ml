import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration
st.set_page_config(
    page_title="EDA Insights | EduPulse Analytics",
    page_icon="🔍",
    layout="wide"
)

# 2. Shared Custom CSS for Visual Consistency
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
    .chart-box {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 1.1rem 1.3rem 0.6rem 1.3rem;
        margin-bottom: 1.2rem;
    }
    .insight-callout {
        background-color: rgba(99, 102, 241, 0.12);
        border-left: 4px solid #6366F1;
        padding: 0.9rem 1.2rem;
        border-radius: 0 10px 10px 0;
        color: #E2E8F0;
        font-size: 0.92rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# 3. Load Data
@st.cache_data
def load_data():
    df = pd.read_csv("data/student-mat.csv", sep=";")
    df["Status"] = df["G3"].apply(lambda x: "At-Risk (<10)" if x < 10 else "On-Track (≥10)")
    return df

df = load_data()

# 4. Hero Header
st.markdown("""
<div class="hero-banner">
    <div class="hero-title">🔍 Deep-Dive Exploratory Data Analysis</div>
    <div class="hero-subtitle">
        Investigate behavioral, demographic, and academic drivers behind student performance and failure risk.
    </div>
</div>
""", unsafe_allow_html=True)

# 5. Interactive Factor Explorer
st.markdown('<div class="chart-box">', unsafe_allow_html=True)
st.subheader("📊 Interactive Academic & Behavioral Factor Explorer")

factor_map = {
    "Past Class Failures (failures)": "failures",
    "Weekly Study Time (1=<2h, 4=>10h)": "studytime",
    "Mother's Education Level (0–4)": "Medu",
    "Father's Education Level (0–4)": "Fedu",
    "Wants Higher Education (yes/no)": "higher",
    "Family Educational Support (yes/no)": "famsup",
    "Extra School Support (yes/no)": "schoolsup",
    "Going Out with Friends (1=Low, 5=High)": "goout",
    "Internet Access at Home (yes/no)": "internet"
}

col_ctrl, col_info = st.columns([1, 2])
with col_ctrl:
    selected_label = st.selectbox("Choose a Factor to Analyze:", list(factor_map.keys()))
    selected_col = factor_map[selected_label]

with col_info:
    st.markdown(f"""
    <div class="insight-callout">
        <strong>How to read this:</strong> The left chart compares final grade distributions (<code>G3</code>) across categories of <b>{selected_col}</b>, while the right chart highlights the exact percentage of <b>At-Risk</b> students in each group.
    </div>
    """, unsafe_allow_html=True)

c1, c2 = st.columns(2)

with c1:
    fig_box = px.box(
        df,
        x=selected_col,
        y="G3",
        color="Status",
        points="all",
        color_discrete_map={"On-Track (≥10)": "#38BDF8", "At-Risk (<10)": "#F43F5E"},
        labels={"G3": "Final Grade (G3)", selected_col: selected_label}
    )
    fig_box.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E2E8F0",
        margin=dict(t=15, b=15, l=10, r=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title_text=""),
        yaxis=dict(gridcolor="rgba(148, 163, 184, 0.15)")
    )
    st.plotly_chart(fig_box, use_container_width=True)

with c2:
    risk_rate = df.groupby(selected_col)["Status"].value_counts(normalize=True).mul(100).rename("Percentage").reset_index()
    fig_bar = px.bar(
        risk_rate,
        x=selected_col,
        y="Percentage",
        color="Status",
        barmode="stack",
        text_auto=".1f",
        color_discrete_map={"On-Track (≥10)": "#38BDF8", "At-Risk (<10)": "#F43F5E"},
        labels={"Percentage": "Cohort Share (%)", selected_col: selected_label}
    )
    fig_bar.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E2E8F0",
        margin=dict(t=15, b=15, l=10, r=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title_text=""),
        yaxis=dict(gridcolor="rgba(148, 163, 184, 0.15)", range=[0, 100])
    )
    st.plotly_chart(fig_bar, use_container_width=True)

st.markdown('</div>', unsafe_allow_html=True)

# 6. Row 2: Absences Scatter & Correlation Heatmap
left_col, right_col = st.columns([1.1, 1])

with left_col:
    st.markdown('<div class="chart-box">', unsafe_allow_html=True)
    st.subheader("📅 Attendance Impact: Absences vs. Final Grade")
    fig_scatter = px.scatter(
        df,
        x="absences",
        y="G3",
        color="Status",
        size="failures",
        size_max=14,
        hover_data=["age", "studytime", "G1", "G2"],
        color_discrete_map={"On-Track (≥10)": "#38BDF8", "At-Risk (<10)": "#F43F5E"},
        labels={"absences": "School Absences (Days)", "G3": "Final Grade (G3)"}
    )
    fig_scatter.add_hline(y=9.5, line_dash="dash", line_color="#FBBF24", annotation_text="Pass Threshold (10)")
    fig_scatter.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E2E8F0",
        margin=dict(t=15, b=15, l=10, r=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title_text=""),
        xaxis=dict(gridcolor="rgba(148, 163, 184, 0.15)"),
        yaxis=dict(gridcolor="rgba(148, 163, 184, 0.15)")
    )
    st.plotly_chart(fig_scatter, use_container_width=True)
    st.caption("Bubble size indicates number of past class failures.")
    st.markdown('</div>', unsafe_allow_html=True)

with right_col:
    st.markdown('<div class="chart-box">', unsafe_allow_html=True)
    st.subheader("🔥 Key Feature Correlation Matrix")
    corr_cols = ["G3", "G2", "G1", "failures", "Medu", "Fedu", "studytime", "goout", "absences", "age"]
    corr_matrix = df[corr_cols].corr().round(2)

    fig_heatmap = px.imshow(
        corr_matrix,
        text_auto=True,
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto"
    )
    fig_heatmap.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E2E8F0",
        margin=dict(t=15, b=15, l=10, r=10),
        coloraxis_showscale=False
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)
    st.caption("Blue = negative correlation with G3 (e.g., failures); Red = positive correlation.")
    st.markdown('</div>', unsafe_allow_html=True)
