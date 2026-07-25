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

# Set the AMFI scheme code for HDFC Top 100
scheme_code = "125497"
url = f"https://api.mfapi.in/mf/{scheme_code}"

# Pretend to be a web browser to prevent the server from blocking us
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print("=" * 60)
print("TASK 4: FETCH LIVE NAV FOR HDFC TOP 100")
print("=" * 60)

success = False
max_retries = 3

for attempt in range(1, max_retries + 1):
    print(f"Attempt {attempt}/{max_retries}: Sending GET request to {url}...")
    try:
        # We increase the timeout limit to 60 seconds
        response = requests.get(url, headers=headers, timeout=60)
        response.raise_for_status()
        
        # Parse the JSON response
        json_data = response.json()
        
        if "data" in json_data and json_data["data"]:
            df = pd.DataFrame(json_data["data"])
            
            # Format the columns
            df["scheme_code"] = scheme_code
            df["scheme_name"] = json_data.get("meta", {}).get("scheme_name", "HDFC Top 100")
            df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
            df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
            
            # Reorder columns
            df = df[["date", "scheme_code", "scheme_name", "nav"]]
            
            # Save as raw CSV
            output_file = os.path.join(raw_dir, f"api_nav_{scheme_code}.csv")
            df.to_csv(output_file, index=False)
            
            print(f"\nSuccess! Fetched {len(df)} NAV entries.")
            print(f"Saved raw CSV to: {output_file}")
            success = True
            break
        else:
            print("Error: No data block found in the API response.")
            break
            
    except requests.exceptions.Timeout:
        print(f"Attempt {attempt} timed out. Retrying...")
        time.sleep(2)  # Wait 2 seconds before retrying
    except Exception as e:
        print(f"Error occurred: {e}")
        break

if not success:
    print("\nCould not fetch the data. Please check your internet connection and try running again.")

print("=" * 60)