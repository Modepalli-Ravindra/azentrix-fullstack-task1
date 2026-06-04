# Azentrix Fullstack Task 1: Scheduled ETL Pipeline

This project implements a complete ETL (Extract, Transform, Load) Pipeline with an automated scheduler. It fetches country data from a public API, cleans and enhances it, stores the processed data in multiple formats (JSON, CSV, and SQLite), logs pipeline execution details, and runs automatically on a scheduled interval.

## 📐 Architecture Diagram

Below is the architectural data flow diagram of the ETL pipeline, visualizing the steps from API extraction through transformation, database loading, log auditing, and scheduling:

![Architecture Diagram](screenshots/architecture-diagram.png)

---

## 🚀 Project Architecture & Files

*   **[main.py](file:///c:/Users/user/OneDrive/Desktop/azentrix-fullstack-task1/main.py)**: Contains the core ETL execution logic, including:
    *   `extract_data()`: Connects to the REST Countries API and downloads the raw dataset.
    *   `transform_data()`: Cleans, formats, and enriches the data.
    *   `load_data(df)`: Writes the processed data to the SQLite database and logs the pipeline's status.
*   **[scheduler.py](file:///c:/Users/user/OneDrive/Desktop/azentrix-fullstack-task1/scheduler.py)**: Leverages `apscheduler` to automatically execute the ETL pipeline every 24 hours.
*   **[requirements.txt](file:///c:/Users/user/OneDrive/Desktop/azentrix-fullstack-task1/requirements.txt)**: Lists Python package dependencies (`pandas`, `requests`, `apscheduler`).
*   **[README.md](file:///c:/Users/user/OneDrive/Desktop/azentrix-fullstack-task1/README.md)**: Documents the workspace directories and commands to set up the project.

---

## 🔍 Step-by-Step Implementation Details

### 📂 Step 1: Directory Structure Creation
*   **Action**: Created a standard modular layout.
*   **Details**: Set up placeholder `.gitkeep` files inside folders so empty directories are correctly tracked in git.
    *   `data/`: Stores local JSON and CSV dumps.
    *   `logs/`: Contains logs tracking script executions.
    *   `database/`: Houses local SQLite `.db` relational database files.
*   **Highlighted Point**: 💡 *This separation follows best practices in software design, isolating raw/processed data from databases, runtime logs, and core logic.*

---

### 📦 Step 2: Dependency Installation
*   **Action**: Installed dependencies and added them to `requirements.txt`.
*   **Details**: Added the three key libraries needed for this pipeline:
    *   `pandas` (For data parsing, cleaning, and SQLite integration)
    *   `requests` (For calling the external REST API)
    *   `apscheduler` (For automated time-interval job scheduling)
*   **Highlighted Point**: 💡 *Dependencies are documented inside `requirements.txt` to ensure reproducible setups across different environments.*

---

### 📥 Step 3: Data Extraction
*   **Action**: Implemented REST API calls in `main.py`.
*   **Details**: Connected to the public REST Countries API:
    `https://restcountries.com/v3.1/all`
*   **Highlighted Point**: ⚠️ *The API now returns a `400 Bad Request` if you attempt to fetch the entire dataset at once. To resolve this, we appended a `fields` filter query parameter (`?fields=name,capital,currencies,region,languages,population,area,flags`), optimizing bandwidth and successfully pulling all 250 countries.*
*   Saved the raw JSON dump to `data/countries.json`.

---

### 🛠️ Step 4: Data Transformation & Format Normalization
*   **Action**: Sanitized the raw API data using Pandas.
*   **Details**:
    *   Filtered out unused fields, selecting only **Country**, **Population**, **Region**, and **Area**.
    *   Normalized string variables by casting to text and stripping whitespaces.
    *   Coerced numeric fields (`Population` and `Area`) to correct floats/ints using `pd.to_numeric(..., errors='coerce')`.
*   **Highlighted Point**: 💡 *Normalizing formats and converting values to standard numeric types protects downstream systems (like databases) from syntax errors and invalid values.*

---

### 🔀 Step 5: Null Value Handling
*   **Action**: Resolved missing values in the dataset.
*   **Details**: Applied `.fillna("Unknown")` to the pandas DataFrame.
*   **Highlighted Point**: 💡 *Any missing metadata (e.g. if a country's area or population is absent in the API response) is cleanly replaced by the string `"Unknown"` to prevent runtime calculations from raising errors or crashing.*

---

### 📈 Step 6: Derived Columns Creation
*   **Action**: Computed two metrics to enhance the dataset.
*   **Details**:
    1.  **`Population Density`**: Calculated as `Population / Area` (rounded to 2 decimal places). Safely returns `0.0` if the area is `0` or `"Unknown"`.
    2.  **`Population Category`**: Groups countries by population size:
        *   **`High`** if population is greater than 50 million (`> 50,000,000`).
        *   **`Medium`** if population is between 10 million and 50 million (`10,000,000` to `50,000,000`).
        *   **`Low`** if population is less than 10 million (`< 10,000,000`).
*   **Highlighted Point**: 💡 *Calculated columns are dynamically evaluated line-by-line while keeping safeguards against divide-by-zero or string operations on unfilled fields.*

---

### 🗃️ Step 7: Load Into SQLite Database
*   **Action**: Exported cleaned data to a relational database.
*   **Details**: Connected to `database/countries.db` using Python's built-in `sqlite3` driver. Loaded the clean DataFrame using pandas `to_sql()` into a table named `countries`.
*   **Highlighted Point**: 💡 *We set `if_exists="replace"` so that the database table is automatically refreshed with the newest country stats on each run without creating duplicates.*

---

### 📝 Step 8: Logging Setup
*   **Action**: Integrated execution logging using Python's `logging` module.
*   **Details**: Configured `logging.basicConfig()` to write log entries to `logs/pipeline.log`.
*   **Highlighted Point**: 💡 *Each successful load registers the execution timestamp, status, and loaded rows (e.g. `SUCCESS Rows=250`), while errors write specific exception details (`FAILURE Error=...`) to ensure easy debugging.*

---

### ⏱️ Step 9: Automatic Scheduling
*   **Action**: Automated job executions using `apscheduler`.
*   **Details**: Created `scheduler.py` using a `BlockingScheduler` which triggers the `etl_pipeline` function from `main.py` at a fixed interval of `24 hours`.
*   **Highlighted Point**: 💡 *This keeps the database up-to-date daily without needing manual cron tasks or complex OS-specific scheduler configurations.*

---

## 🚀 Getting Started

### 1. Set Up a Virtual Environment
```bash
python -m venv venv
source venv/Scripts/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Running the Pipeline (Manual)
Run the ETL process manually once:
```bash
python main.py
```

### 4. Running the Scheduler (Automated)
Run the background scheduler to run the pipeline automatically every 24 hours:
```bash
python scheduler.py
```

---

## 🖥️ Pipeline Outputs & Executions

Below are visual confirmations of the ETL pipeline stages running successfully.

### Pipeline Execution
Manual terminal execution of [main.py](file:///c:/Users/user/OneDrive/Desktop/azentrix-fullstack-task1/main.py), showing the extraction, transformation, data validation, loading into SQLite, and final execution summary:

![Pipeline Execution](screenshots/pipeline-execution.png)

### SQLite Database Output
The final table records inside `database/countries.db` viewed in DB Browser for SQLite, displaying both original and newly derived columns:

![SQLite Database](screenshots/sqlite-database.png)

### Pipeline Logs
The file [logs/pipeline.log](file:///c:/Users/user/OneDrive/Desktop/azentrix-fullstack-task1/logs/pipeline.log) showing execution tracking and status reporting:

![Pipeline Logs](screenshots/pipeline-log.png)
