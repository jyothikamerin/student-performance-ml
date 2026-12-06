# 🎓 EduPulse: Early Academic Risk Intelligence & Student Performance Dashboard

An end-to-end Machine Learning and interactive decision-support web application built with **Python, Scikit-learn, Plotly, and Streamlit** to identify students at risk of failing (`Final Grade G3 < 10`) early enough for faculty intervention.

---

## 🎯 Business Problem & Solution
Educational institutions often identify struggling students only after final exams, when it is too late to intervene. **EduPulse** solves this by framing student performance as a two-stage early-warning system:
1. **Stage 1 — Day-One Enrollment Model:** Evaluates baseline failure risk using demographic, behavioral, and historical academic features (`failures`, `absences`, `studytime`, family support) *before* any term grades exist.
2. **Stage 2 — Mid-Semester Check-In Model:** Incorporates Period 1 (`G1`) and Period 2 (`G2`) exam scores to deliver high-precision mid-term risk alerts without data leakage.

---

## ✨ Key Application Features
* **Executive Overview (`app.py`):** Interactive KPI cards, cohort filters (Campus, Gender, Study Time), final grade distributions, and term-by-term academic trajectories (`G1 → G2 → G3`).
* **Exploratory Data Analysis (`pages/1_EDA_Insights.py`):** Dynamic factor explorer comparing grade distributions and failure rates across behavioral drivers, attendance scatter plots, and a feature correlation heatmap.
* **Live "At-Risk" Simulator (`pages/2_Risk_Predictor.py`):** Real-time what-if simulator with a dual-stage model toggle, probability risk gauge, and Random Forest feature importance explainability.
* **Batch Cohort Scoring (`pages/3_Batch_Upload.py`):** Allows advisors to upload a student roster CSV, auto-detects available columns, prioritizes students into risk tiers, and exports a downloadable intervention report.

---

## 🛠️ Tech Stack
* **Data Processing & ML:** Python, Pandas, NumPy, Scikit-learn (`Pipeline`, `ColumnTransformer`, `RandomForestClassifier`), Joblib
* **Visualization & Web App:** Streamlit (Multi-page architecture), Plotly Express & Graph Objects

---

## 📂 Project Structure
```text
student-performance-ml/
├── .streamlit/
│   └── config.toml           # Custom dark-mode theme configuration
├── data/
│   └── student-mat.csv       # UCI Student Performance Dataset
├── models/
│   ├── enrollment_model.pkl  # Stage 1 Random Forest pipeline
│   └── midterm_model.pkl     # Stage 2 Random Forest pipeline
├── pages/
│   ├── 1_EDA_Insights.py     # Interactive factor & correlation explorer
│   ├── 2_Risk_Predictor.py   # Live student simulator & risk gauge
│   └── 3_Batch_Upload.py     # Batch CSV scoring & report export
├── src/
│   └── train.py              # Preprocessing & dual-model training script
├── app.py                    # Executive Overview home dashboard
├── requirements.txt          # Project dependencies
└── README.md
```

---

## 🚀 How to Run Locally
1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd student-performance-ml
   ```
2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   # macOS/Linux:
   source venv/bin/activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Train models & launch the dashboard:**
   ```bash
   python src/train.py
   streamlit run app.py
   ```
