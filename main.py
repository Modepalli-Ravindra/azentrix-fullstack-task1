import os
import json
import requests
import sqlite3
import logging
import pandas as pd

# Configure logging
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename=os.path.join("logs", "pipeline.log"),
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

def extract_data():
    url = "https://restcountries.com/v3.1/all?fields=name,capital,currencies,region,languages,population,area,flags"
    print(f"Fetching data from {url}...")
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        print(f"Successfully fetched {len(data)} countries.")
        
        # Save data to data/countries.json
        output_file = os.path.join("data", "countries.json")
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"Data successfully saved to {output_file}")
        return data
    except Exception as e:
        print(f"Error during data extraction: {e}")
        return None

def transform_data():
    input_file = os.path.join("data", "countries.json")
    output_json = os.path.join("data", "transformed_countries.json")
    output_csv = os.path.join("data", "transformed_countries.csv")
    
    print(f"Reading data from {input_file} for transformation...")
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
            
        # Parse into a raw list allowing None/missing values
        parsed_list = []
        for item in raw_data:
            parsed_list.append({
                "Country": item.get("name", {}).get("common"),
                "Population": item.get("population"),
                "Region": item.get("region"),
                "Area": item.get("area")
            })
            
        # Create DataFrame
        df = pd.DataFrame(parsed_list)
        
        # 1. Normalize formats (standardize column types, handle numeric parsing)
        df["Country"] = df["Country"].astype(str).str.strip()
        df["Region"] = df["Region"].astype(str).str.strip()
        df["Population"] = pd.to_numeric(df["Population"], errors='coerce')
        df["Area"] = pd.to_numeric(df["Area"], errors='coerce')
        
        # 2. Handle Null Values: replace NaN/None with "Unknown"
        df = df.fillna("Unknown")
        
        # 3. Derive 2 columns safely handling "Unknown"
        def calculate_density(row):
            pop = row["Population"]
            area = row["Area"]
            if pop == "Unknown" or area == "Unknown" or float(area) <= 0:
                return 0.0
            try:
                return round(float(pop) / float(area), 2)
            except Exception:
                return 0.0
                
        def get_category(row):
            pop = row["Population"]
            if pop == "Unknown":
                return "Unknown"
            try:
                pop_val = float(pop)
                if pop_val > 50000000:
                    return "High"
                elif pop_val >= 10000000:
                    return "Medium"
                else:
                    return "Low"
            except Exception:
                return "Unknown"
                
        df["Population Density"] = df.apply(calculate_density, axis=1)
        df["Population Category"] = df.apply(get_category, axis=1)
        
        print(f"Transformed {len(df)} records.")
        print("\nFirst 5 records of transformed data:")
        print(df.head())
        
        # Save to JSON
        # Convert DataFrame to dictionary list to save as JSON
        transformed_list = df.to_dict(orient="records")
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(transformed_list, f, indent=4, ensure_ascii=False)
        print(f"Transformed data successfully saved to {output_json}")
        
        # Save to CSV
        df.to_csv(output_csv, index=False, encoding='utf-8')
        print(f"Transformed data successfully saved to {output_csv}")
        
        return df
    except Exception as e:
        print(f"Error during data transformation: {e}")
        return None

def load_data(df):
    if df is None:
        print("No data to load into database.")
        logging.error("FAILURE Rows=0 (DataFrame is None)")
        return
    db_file = os.path.join("database", "countries.db")
    print(f"Loading data into SQLite database at {db_file}...")
    try:
        conn = sqlite3.connect(db_file)
        df.to_sql(
            "countries",
            conn,
            if_exists="replace",
            index=False
        )
        conn.close()
        print("Data successfully loaded into database.")
        logging.info(f"SUCCESS Rows={len(df)}")
    except Exception as e:
        print(f"Error during loading to SQLite: {e}")
        logging.error(f"FAILURE Error={e}")

def etl_pipeline():
    print("ETL Pipeline execution started...")
    extract_data()
    df = transform_data()
    load_data(df)
    print("ETL Pipeline execution finished successfully.")

def main():
    print("Welcome to Azentrix Fullstack Task 1 - Main Application")
    etl_pipeline()

if __name__ == "__main__":
    main()
