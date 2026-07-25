import os
import glob
import pandas as pd


if os.path.exists(os.path.join("Data", "Raw")):
    raw_dir = os.path.join("Data", "Raw")
elif os.path.exists(os.path.join("data", "raw")):
    raw_dir = os.path.join("data", "raw")
else:
    raw_dir = "data/raw"


csv_files = glob.glob(os.path.join(raw_dir, "*.csv"))
production_files = [
    f for f in csv_files 
    if os.path.basename(f).startswith(("01_", "02_", "03_", "04_", "05_", "06_", "07_", "08_", "09_", "10_"))
]

print("=" * 60)
print("TASK 3: LOADING & INSPECTING THE 10 PROVIDED DATASETS")
print("=" * 60)


for file_path in sorted(production_files):
    file_name = os.path.basename(file_path)
    try:
        df = pd.read_csv(file_path)
        print(f"\nDataset Name: {file_name}")
        print(f"Shape (Rows, Columns): {df.shape}")
        print("-" * 40)
        print("Data Types:")
        print(df.dtypes)
        print("-" * 40)
        print("First 3 Rows (Head):")
        print(df.head(3))
        print("=" * 60)
    except Exception as e:
        print(f"Error loading {file_name}: {e}")