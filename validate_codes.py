import os
import pandas as pd

# Step 1: Locate the correct Raw and Reports directories
if os.path.exists(os.path.join("Data", "Raw")):
    raw_dir = os.path.join("Data", "Raw")
    reports_dir = "reports"
elif os.path.exists(os.path.join("data", "raw")):
    raw_dir = os.path.join("data", "raw")
    reports_dir = "reports"
else:
    raw_dir = "data/raw"
    reports_dir = "reports"

# Ensure the reports folder exists
os.makedirs(reports_dir, exist_ok=True)

# Step 2: Load the master and history datasets
master_path = os.path.join(raw_dir, "01_fund_master.csv")
history_path = os.path.join(raw_dir, "02_nav_history.csv")

try:
    df_master = pd.read_csv(master_path)
    df_history = pd.read_csv(history_path)

    print("=" * 60)
    print("TASK 7: AMFI CODE REFERENCE INTEGRITY CHECK")
    print("=" * 60)

    # Step 3: Use Pandas merge/join to check for mismatches
    # We perform a left join. We add an 'indicator=True' to see if matches exist.
    merged = pd.merge(
        df_master[['amfi_code']], 
        df_history[['amfi_code']].drop_duplicates(), 
        on='amfi_code', 
        how='left', 
        indicator=True
    )

    # Find codes that only exist in the master list (meaning they are missing from nav_history)
    missing_codes = merged[merged['_merge'] == 'left_only']['amfi_code'].unique()

    # Step 4: Write the text content for your report
    report_content = f"""BLUESTOCK FINTECH - MUTUAL FUND ANALYTICS CAPSTONE
DAY 1: DATA QUALITY REPORT (TASK 7)
--------------------------------------------------
Validation Run Date: 2026-07-25

1. Scope of Validation:
   - Dimension/Master Dataset: 01_fund_master.csv ({len(df_master)} Rows)
   - Fact/History Dataset: 02_nav_history.csv ({len(df_history)} Rows)

2. Scheme Code Counts:
   - Unique AMFI codes in Master File: {df_master['amfi_code'].nunique()}
   - Unique AMFI codes in History File: {df_history['amfi_code'].nunique()}

3. Referential Integrity Check (Pandas Merge/Join):
   - Method: Left Join from Fund Master to NAV History on 'amfi_code'
   - Number of Master Scheme Codes missing in NAV History: {len(missing_codes)}
"""

    if len(missing_codes) == 0:
        report_content += """
4. Validation Status: PASS
   - Every AMFI scheme code present in the Fund Master successfully exists in the NAV History dataset.
   - Referential integrity is fully maintained.
"""
    else:
        report_content += f"""
4. Validation Status: WARNING
   - There are {len(missing_codes)} scheme code(s) in '01_fund_master' missing from '02_nav_history'.
   - List of missing codes: {list(missing_codes)}
"""

    # Step 5: Save as a text file in your reports folder
    report_file_path = os.path.join(reports_dir, "data_quality_report.txt")
    with open(report_file_path, "w", encoding="utf-8") as f:
        f.write(report_content)

    # Print the report to the terminal as well
    print(report_content)
    print(f"Successfully generated and saved: {report_file_path}")

except Exception as e:
    print(f"Error during validation: {e}")

print("=" * 60)