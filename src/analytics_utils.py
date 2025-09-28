import os
import sqlite3
import pandas as pd
import datetime
import numpy as np

# ---------------------------
# Absolute path to forms.db
# ---------------------------
EXTRACTED_DIR = "extracted"
os.makedirs(EXTRACTED_DIR, exist_ok=True)
DB_PATH = os.path.abspath(os.path.join(EXTRACTED_DIR, "forms.db"))

# ---------------------------
# Load all forms from DB
# ---------------------------
def load_all_forms(db_name=None):
    if db_name is None:
        db_name = DB_PATH
    conn = sqlite3.connect(db_name)
    try:
        df = pd.read_sql_query("SELECT * FROM forms", conn)
    except Exception as e:
        # If table doesn't exist, return empty DataFrame
        df = pd.DataFrame(columns=["id", "field", "value"])
    conn.close()
    return df

# ---------------------------
# Field statistics
# ---------------------------
def get_field_stats(field_name, db_name=None):
    df = load_all_forms(db_name)
    values = df[df["field"] == field_name]["value"]
    return {
        "count": len(values),
        "unique": values.nunique(),
        "most_common": values.mode()[0] if not values.empty else None
    }

# ---------------------------
# Detect anomalies
# ---------------------------
def detect_anomalies(df):
    anomalies = {}

    # 1. Missing values
    missing_counts = df[df["value"].isnull()].groupby("field").size().to_dict()
    if missing_counts:
        anomalies["Missing Fields"] = missing_counts

    # 2. Invalid DOBs
    dob_entries = df[df["field"] == "DOB"]["value"].dropna()
    invalid_dobs = []
    for dob in dob_entries:
        try:
            date_obj = datetime.datetime.strptime(dob, "%d/%m/%Y")
            if date_obj.year < 1900 or date_obj.year > datetime.datetime.now().year:
                invalid_dobs.append(dob)
        except:
            invalid_dobs.append(dob)
    if invalid_dobs:
        anomalies["Invalid DOBs"] = invalid_dobs

    # 3. Suspicious Names
    name_entries = df[df["field"] == "Name"]["value"].dropna()
    invalid_names = [n for n in name_entries if len(n) < 2 or n.isdigit()]
    if invalid_names:
        anomalies["Suspicious Names"] = invalid_names

    # 4. Numeric Outliers (example: Age, Salary, Revenue if present)
    numeric_fields = ["Age", "Salary", "Revenue"]
    for field in numeric_fields:
        field_values = df[df["field"] == field]["value"].dropna()
        numeric_values = []
        for val in field_values:
            try:
                numeric_values.append(float(val))
            except:
                continue
        if numeric_values:
            arr = np.array(numeric_values)
            q1, q3 = np.percentile(arr, [25, 75])
            iqr = q3 - q1
            lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
            outliers = [v for v in numeric_values if v < lower or v > upper]
            if outliers:
                anomalies[f"Outliers in {field}"] = outliers

    return anomalies

# ---------------------------
# Generate insights
# ---------------------------
def get_insights(db_name=None):
    if db_name is None:
        db_name = DB_PATH

    df = load_all_forms(db_name)
    insights = {}

    if df.empty:
        return {"Error": "No forms processed yet."}

    insights["Total Forms"] = df["id"].nunique()

    if "Name" in df["field"].values:
        name_stats = get_field_stats("Name", db_name)
        insights["Most Common Applicant Name"] = name_stats["most_common"]

    dob_missing = df[(df["field"] == "DOB") & (df["value"].isnull())].shape[0]
    insights["Forms Missing DOB"] = dob_missing

    anomalies = detect_anomalies(df)
    if anomalies:
        insights["Anomalies Detected"] = anomalies

    return insights
