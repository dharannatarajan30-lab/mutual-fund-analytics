import os
import json
import requests
import time
import pandas as pd

# Step 1: Locate the correct Raw directory
if os.path.exists(os.path.join("Data", "Raw")):
    raw_dir = os.path.join("Data", "Raw")
elif os.path.exists(os.path.join("data", "raw")):
    raw_dir = os.path.join("data", "raw")
else:
    raw_dir = "data/raw"

# Step 2: Set the AMFI scheme codes for the 5 key schemes
SCHEMES = {
    "119551": "SBI_Bluechip",
    "120503": "ICICI_Bluechip",
    "118632": "Nippon_Large_Cap",
    "119092": "Axis_Bluechip",
    "120841": "Kotak_Bluechip"
}

# Browser headers to prevent server block
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print("=" * 60)
print("TASK 5: FETCH NAV FOR 5 KEY SCHEMES")
print("=" * 60)

success_count = 0
max_retries = 3

for code, name in SCHEMES.items():
    url = f"https://api.mfapi.in/mf/{code}"
    print(f"\nProcessing {name} (AMFI: {code})...")
    
    success = False
    for attempt in range(1, max_retries + 1):
        print(f"  Attempt {attempt}/{max_retries}: GET {url}...")
        try:
            # Send API request
            response = requests.get(url, headers=headers, timeout=60)
            response.raise_for_status()
            
            json_data = response.json()
            
            if "data" in json_data and json_data["data"]:
                df = pd.DataFrame(json_data["data"])
                
                # Format columns
                df["scheme_code"] = code
                df["scheme_name"] = json_data.get("meta", {}).get("scheme_name", name)
                df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
                df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
                
                # Reorder columns
                df = df[["date", "scheme_code", "scheme_name", "nav"]]
                
                # Save as separate raw CSV file
                output_file = os.path.join(raw_dir, f"api_nav_{code}.csv")
                df.to_csv(output_file, index=False)
                
                print(f"  Success! Saved {len(df)} rows to {output_file}")
                success = True
                success_count += 1
                break
            else:
                print("  Error: No data block in response.")
                break
        except requests.exceptions.Timeout:
            print(f"  Timeout on attempt {attempt}. Retrying...")
            time.sleep(2)
        except Exception as e:
            print(f"  Error: {e}")
            break
            
    # Politeness delay between API calls to prevent getting blocked
    time.sleep(1)

print("\n" + "=" * 60)
print(f"TASK 5 COMPLETE: {success_count}/5 files successfully downloaded to {raw_dir}")
print("=" * 60)