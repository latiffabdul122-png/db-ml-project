# Diabetes Classification Pipeline (PostgreSQL + Scikit-Learn)

## Overview
End-to-end two-way data and machine learning pipeline using PostgreSQL in Docker and Python (`pandas`, `scikit-learn`, `SQLAlchemy`, and `psycopg`). Patient records are loaded into PostgreSQL, preprocessed and trained with a `RandomForestClassifier`, and test predictions are written back to the database[cite: 10, 11].

## Architecture & Database Schema
- **Database:** `healthcare_db` running in Docker container `ml_postgres_db` (`postgres:16-alpine`) on host port `5433` mapped to container port `5432`[cite: 8, 10].
- **`patients` (768 rows):** Stores `patient_id` (`SERIAL PRIMARY KEY`), clinical features (`pregnancies`, `glucose`, `blood_pressure`, `skin_thickness`, `insulin`, `bmi`, `diabetes_pedigree`, `age`), and `outcome`[cite: 3, 7, 9, 10, 11].
- **`predictions` (154 rows):** Stores `prediction_id`, `patient_id` (`FOREIGN KEY` referencing `patients(patient_id)` with `ON DELETE CASCADE`), `predicted_outcome`, `probability`, `model_used`, and `created_at`, indexed on `patient_id`[cite: 3, 7, 10, 11].

## Pipeline & Preprocessing
1. **Ingest (`load_data.py`):** Reads `diabetes.csv` and appends 768 records into the `patients` table[cite: 1, 9, 11].
2. **Train & Predict (`run_ml.py`):**
   - Queries all rows from `patients`[cite: 1, 10].
   - Replaces invalid `0` values in clinical columns (`glucose`, `blood_pressure`, `skin_thickness`, `insulin`, `bmi`) with column medians[cite: 1, 10].
   - Splits data (`test_size=0.2, random_state=42`) and scales features with `StandardScaler`[cite: 10].
   - Trains a `RandomForestClassifier`, writes 154 test predictions back to `predictions`, and joins `patients` with `predictions` for display[cite: 1, 10, 11].

## Model Evaluation Metrics (`RandomForestClassifier`)
- **Accuracy:** `0.7662`[cite: 1, 10, 11]
- **Precision:** `0.6667`[cite: 1, 10, 11]
- **Recall:** `0.6909`[cite: 1, 10, 11]
- **F1-Score:** `0.6786`[cite: 1, 10, 11]

## Project Files
- `docker-compose.yml` — PostgreSQL 16 container and `init.sql` mount configuration[cite: 8]
- `init.sql` — `patients` and `predictions` table definitions, foreign key, and index[cite: 7]
- `requirements.txt` — Python dependencies
- `load_data.py` — Loads `diabetes.csv` into `patients`[cite: 9]
- `run_ml.py` — Preprocesses data, trains the model, saves predictions, and prints joined results[cite: 1, 10]
- `diabetes.csv` — Input dataset (768 records)[cite: 1, 11]
