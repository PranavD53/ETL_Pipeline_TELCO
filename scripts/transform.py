# ===========================
# transform.py
# ===========================
 
import os
import pandas as pd
 
def transform_data(raw_path):
    # Ensure the path is relative to project root
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # go up one level
    staged_dir = os.path.join(base_dir, "data", "staged")
    os.makedirs(staged_dir, exist_ok=True)
 
    df = pd.read_csv(raw_path)
 
        #Cleaning
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

    numeric_cols = ["tenure", "MonthlyCharges", "TotalCharges"]
    categorical_cols = [col for col in df.columns if col not in numeric_cols]

    for col in numeric_cols:
        df[col] = df[col].fillna(df[col].median())

    for col in categorical_cols:
        df[col] = df[col].fillna("Unknown")

    #Feature Engineering

    #1.tenure_group
    def tenure_group(t):
        if t <= 12:
            return "New"
        elif t <= 36:
            return "Regular"
        elif t <= 60:
            return "Loyal"
        else:
            return "Champion"

    df["tenure_group"] = df["tenure"].apply(tenure_group)

    #2.monthly_charge_segment
    def monthly_segment(x):
        if x < 30:
            return "Low"
        elif x <= 70:
            return "Medium"
        else:
            return "High"

    df["monthly_charge_segment"] = df["MonthlyCharges"].apply(monthly_segment)

    #3.has_internet_service
    df["has_internet_service"] = df["InternetService"].map({
        "DSL": 1,
        "Fiber optic": 1,
        "No": 0
    }).fillna(0)

    #4.is_multi_line_user
    df["is_multi_line_user"] = df["MultipleLines"].apply(lambda x: 1 if x == "Yes" else 0)

    #5.contract_type_code
    df["contract_type_code"] = df["Contract"].map({
        "Month-to-month": 0,
        "One year": 1,
        "Two year": 2
    }).fillna(-1)

    #Dropping unnecessary columns

    df = df.drop(columns=["customerID", "gender", "SeniorCitizen", "Partner", "Dependents",
                          "PhoneService", "MultipleLines", "OnlineSecurity",
                          "OnlineBackup", "DeviceProtection", "TechSupport",
                          "StreamingTV", "StreamingMovies", "PaperlessBilling"])
    
    df=df.drop_duplicates()
 
     # Save transformed data

    staged_path = os.path.join(staged_dir, "churn_staged.csv")
    df.to_csv(staged_path, index=False)
    print(f"✅ Data transformed and saved at: {staged_path}")
    return staged_path


 
if __name__ == "__main__":
    from extract import extract_data
    raw_path = extract_data()
    transform_data(raw_path)
 