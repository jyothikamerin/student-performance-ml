import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score

# 1. Load dataset
df = pd.read_csv("data/student-mat.csv", sep=";")

# 2. Define target variable: 1 = At-Risk (Final Grade G3 < 10), 0 = Safe
df["at_risk"] = (df["G3"] < 10).astype(int)

# 3. Select clean, high-impact features for our dashboard & models
base_features = [
    "school", "sex", "age", "address", "famsize", "Pstatus",
    "Medu", "Fedu", "studytime", "failures", "schoolsup",
    "famsup", "paid", "activities", "higher", "internet",
    "romantic", "famrel", "freetime", "goout", "health", "absences"
]

midterm_features = base_features + ["G1", "G2"]

def build_and_train(feature_list, model_name):
    X = df[feature_list]
    y = df["at_risk"]

    # Separate numeric and categorical columns
    num_cols = X.select_dtypes(include=["int64", "float64"]).columns.tolist()
    cat_cols = X.select_dtypes(include=["object"]).columns.tolist()

    # Preprocessing pipeline
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), num_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols)
        ]
    )

    # Full ML Pipeline
    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("classifier", RandomForestClassifier(n_estimators=200, random_state=42, class_weight="balanced"))
    ])

    # Stratified train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Train
    pipeline.fit(X_train, y_train)

    # Evaluate
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]
    
    print(f"\n{'='*40}")
    print(f"MODEL REPORT: {model_name}")
    print(f"{'='*40}")
    print(classification_report(y_test, y_pred))
    print(f"ROC-AUC Score: {roc_auc_score(y_test, y_prob):.3f}")

    # Save model artifact
    os.makedirs("models", exist_ok=True)
    save_path = f"models/{model_name}.pkl"
    joblib.dump({"pipeline": pipeline, "features": feature_list}, save_path)
    print(f"Saved model to {save_path}")

if __name__ == "__main__":
    # Model 1: Enrollment Stage (No G1/G2 grades yet)
    build_and_train(base_features, "enrollment_model")
    
    # Model 2: Mid-Semester Stage (Includes G1 and G2 grades)
    build_and_train(midterm_features, "midterm_model")