import os
import pandas as pd
from load import get_supabase_client
from supabase import Client


base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
staged_dir = os.path.join(base_dir, "data", "staged")

df=pd.read_csv(os.path.join(staged_dir, "churn_staged.csv"))
original_row_count = df.shape[0]


def check_missing_values(df, columns):
    missing = {col: df[col].isnull().sum() for col in columns}
    return missing

def check_unique_rows(df, original_row_count):
    unique_count = df.drop_duplicates().shape[0]
    return unique_count == original_row_count, unique_count

def check_segments_exist(df, segment_columns):
    segments_missing = {}
    for col in segment_columns:
        if df[col].isnull().any():
            segments_missing[col] = df[col].isnull().sum()
    return segments_missing

def check_contract_codes(df, valid_codes={0, 1, 2}):
    invalid_codes = df[~df['contract_type_code'].isin(valid_codes)]['contract_type_code'].unique()
    return invalid_codes

def check_supabase_row_count(df, client: Client, table_name: str):
    response = client.table(table_name).select("id").execute()
    supabase_count = len(response.data)
    return df.shape[0] == supabase_count, supabase_count


missing_values = check_missing_values(df, ['tenure', 'MonthlyCharges', 'TotalCharges'])

unique_ok, unique_count = check_unique_rows(df, original_row_count)

segment_missing = check_segments_exist(df, ['tenure_group', 'monthly_charge_segment'])

invalid_contract_codes = check_contract_codes(df)


supabase = get_supabase_client()
TABLE_NAME = "churn_data"
row_count_ok, supabase_count = check_supabase_row_count(df, supabase, TABLE_NAME)

print("\n===== VALIDATION SUMMARY =====\n")

print("1. Missing Values:")
for col, missing in missing_values.items():
    print(f"  - {col}: {missing} missing")

print(f"\n2. Unique Row Check: {'PASS' if unique_ok else 'FAIL'} (Unique rows: {unique_count})")

print(f"\n3. Segment Columns Check:")
if not segment_missing:
    print("  All segment columns exist and have values.")
else:
    for col, missing in segment_missing.items():
        print(f"  - {col}: {missing} missing values")

print(f"\n4. Contract Codes Check:")
if len(invalid_contract_codes) == 0:
    print("  All contract codes are valid.")
else:
    print(f"  Invalid contract codes found: {invalid_contract_codes}")

print(f"\n5. Supabase Row Count Check: {'PASS' if row_count_ok else 'FAIL'} (Supabase rows: {supabase_count}, CSV rows: {df.shape[0]})")

    