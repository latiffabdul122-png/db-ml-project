import pandas as pd
from sqlalchemy import create_engine

DB_URL = "postgresql+psycopg://postgres:password123@localhost:5433/healthcare_db"
engine = create_engine(DB_URL)

df = pd.read_csv("diabetes.csv")
df.columns = [
    "pregnancies", "glucose", "blood_pressure", "skin_thickness",
    "insulin", "bmi", "diabetes_pedigree", "age", "outcome"
]

df.to_sql("patients", engine, if_exists="append", index=False)
print(f"Success! Loaded {len(df)} Kaggle records into PostgreSQL 'patients' table.")
