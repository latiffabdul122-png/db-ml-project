import pandas as pd
from sqlalchemy import create_engine, text
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

DB_URL = "postgresql+psycopg://postgres:password123@localhost:5433/healthcare_db"
engine = create_engine(DB_URL)

# 1. Retrieve data directly from PostgreSQL
df = pd.read_sql("SELECT * FROM patients;", engine)
print(f"1. Retrieved {len(df)} records directly from PostgreSQL.")

# 2. Preprocessing: replace invalid 0s in medical fields with median, then scale
zero_cols = ["glucose", "blood_pressure", "skin_thickness", "insulin", "bmi"]
for col in zero_cols:
    df[col] = df[col].replace(0, df[col].median())

features = [
    "pregnancies", "glucose", "blood_pressure", "skin_thickness",
    "insulin", "bmi", "diabetes_pedigree", "age"
]
X = df[features]
y = df["outcome"]

X_train, X_test, y_train, y_test, id_train, id_test = train_test_split(
    X, y, df["patient_id"], test_size=0.2, random_state=42
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
print("2. Data cleaned and normalized using StandardScaler.")

# 3. Train & evaluate Random Forest model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train_scaled, y_train)

y_pred = model.predict(X_test_scaled)
y_prob = model.predict_proba(X_test_scaled)[:, 1]

print("\n3. Model Evaluation Metrics:")
print(f"   - Accuracy : {accuracy_score(y_test, y_pred):.4f}")
print(f"   - Precision: {precision_score(y_test, y_pred):.4f}")
print(f"   - Recall   : {recall_score(y_test, y_pred):.4f}")
print(f"   - F1-Score : {f1_score(y_test, y_pred):.4f}")

# 4. Save predictions back to PostgreSQL
pred_df = pd.DataFrame({
    "patient_id": id_test.values,
    "predicted_outcome": y_pred,
    "probability": y_prob.round(4),
    "model_used": "RandomForestClassifier"
})

with engine.begin() as conn:
    conn.execute(text("TRUNCATE TABLE predictions RESTART IDENTITY;"))

pred_df.to_sql("predictions", engine, if_exists="append", index=False)
print(f"\n4. Saved {len(pred_df)} predictions back into PostgreSQL 'predictions' table.")

# 5. Re-display joined results from database
join_query = """
SELECT 
    p.patient_id,
    p.glucose,
    p.bmi,
    p.age,
    p.outcome AS actual,
    pr.predicted_outcome AS predicted,
    pr.probability
FROM patients p
JOIN predictions pr ON p.patient_id = pr.patient_id
LIMIT 10;
"""
final_results = pd.read_sql(join_query, engine)
print("\n5. Re-displayed Results from Database JOIN:")
print(final_results.to_string(index=False))
