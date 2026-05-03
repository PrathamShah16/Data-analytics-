# HIT 215 — Quality Metric Dashboard
## Advanced Healthcare Data Analytics | Spring 2026

**Course:** HIT 215 – Advanced Analytics  
**Instructor:** Dr. Steven C. Lindo  
**Team:** Pratham Shah, Sowjanya, Hiren  
**Theme:** Theme B — Hospital-Wide Quality Performance  
**Audience:** Chief Medical Officer / Quality Department  
**Database:** `student_pratham_sowjanya_hiren_project_db`

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Prerequisites](#prerequisites)
3. [Setup Instructions](#setup-instructions)
4. [Running the Application](#running-the-application)
5. [API Documentation](#api-documentation)
6. [KPI Definitions](#kpi-definitions)
7. [Known Limitations & Ethical Considerations](#known-limitations--ethical-considerations)
8. [Data Source Citation](#data-source-citation)

---

## Project Overview

This project implements a production-style interactive quality metric dashboard using the MIMIC-III demo clinical database. The dashboard surfaces five key performance indicators (KPIs) relevant to hospital-wide quality:

| # | KPI | Type |
|---|-----|------|
| 1 | % Female Patients Readmitted Within 7 Days | Primary |
| 2 | % ICU Patients Readmitted Within 48 Hours | Primary |
| 3 | In-Hospital Mortality Rate | Primary |
| 4 | % Deaths — Patients Age > 60 | Secondary |
| 5 | Avg Female Patient Satisfaction Score | Secondary (SYNTHETIC) |

**Stack:**  
- MySQL 8.0.42 — schema, indexes, views, stored procedure  
- Python 3.10+ — ETL pipeline (`etl.py`), EDA (`eda_notebook.py`)  
- Flask — REST API backend (`app.py`, port 5000)  
- Plotly Dash + Dash Bootstrap Components — interactive dashboard (`dashboard.py`, port 8050)  
- Google Colab — EDA notebook (`eda_notebook.py` with `# %%` cells)

---

## Prerequisites

- **MySQL 8.0.42** installed and running (local or university server)
- **MIMIC-III demo data** already loaded into schema `mimiciii` on the MySQL server
- **Python 3.10 or later**
- Your MySQL user must have:
  - `CREATE`, `INDEX` on `mimiciii.*` (for performance indexes)
  - `ALL PRIVILEGES` on `student_pratham_sowjanya_hiren_project_db.*`

---

## Setup Instructions

### 1. Clone / Download the Project

```bash
# If using git:
git clone <repo-url>
cd project1

# Or simply unzip the project folder and cd into it.
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Database Credentials

Set environment variables **before** running any Python script:

```bash
# macOS / Linux
export DB_HOST="localhost"
export DB_PORT="3306"
export DB_USER="your_mysql_username"
export DB_PASSWORD="your_mysql_password"
export DB_NAME="student_pratham_sowjanya_hiren_project_db"
```

```powershell
# Windows PowerShell
$env:DB_HOST     = "localhost"
$env:DB_PORT     = "3306"
$env:DB_USER     = "your_mysql_username"
$env:DB_PASSWORD = "your_mysql_password"
$env:DB_NAME     = "student_pratham_sowjanya_hiren_project_db"
```

Alternatively, edit the `DB_CONFIG` dict at the top of `etl.py`, `app.py`, and `dashboard.py` directly.

### 4. Run the Schema Script

This creates the project database, derived tables, indexes, views, and stored procedure.  
**It does NOT touch or recreate any MIMIC-III base tables.**

```bash
mysql -u your_username -p < schema.sql
```

Or from inside MySQL Workbench: open `schema.sql` and click Run.

**Expected output:** no errors. The script is idempotent (safe to re-run).

---

## Running the Application

### Step 1 — Run the ETL Pipeline

Populates all KPI tables by calling `refresh_all_kpis()`:

```bash
python etl.py
```

Expected console output:
```
==========================================================================================
  HIT 215 — Quality Metric Dashboard | ETL Validation Report
  Run at: 2026-04-20 14:00:00
==========================================================================================

  KPI 1: Female 7-Day Readmission Rate
    Value      : 12.50 %
    Status     : ✅ GREEN
    ...
```

ETL also writes a log file `etl.log` in the project directory.

### Step 2 — Start the Flask API

```bash
python app.py
```

Flask will start on **http://localhost:5000**. Keep this terminal open.

### Step 3 — Start the Dash Dashboard

Open a **second terminal** and run:

```bash
python dashboard.py
```

Dash will start on **http://localhost:8050**. Open this URL in your browser.

### Step 4 — Open the Dashboard

Navigate to: **http://localhost:8050**

The dashboard loads live data from the Flask API. Use the **"Refresh KPIs"** button to recompute all KPI values on demand.

---

## EDA Notebook (Google Colab)

The file `eda_notebook.py` is formatted with `# %%` cell markers for use in Google Colab:

1. Open [colab.research.google.com](https://colab.research.google.com)
2. Create a new notebook
3. Paste the contents of `eda_notebook.py` cell by cell (each `# %%` = new cell)
4. Update `DB_CONFIG` with your credentials
5. Run all cells in order

---

## API Documentation

All endpoints return `application/json`. Base URL: `http://localhost:5000`

### `GET /api/kpis`
Returns all 5 KPI values with metadata and threshold status.

**Example response:**
```json
[
  {
    "kpi_id": 1,
    "name": "Female 7-Day Readmission Rate",
    "value": 12.5,
    "unit": "%",
    "benchmark_low": 15.0,
    "benchmark_high": 20.0,
    "direction": "lower_better",
    "status": "GREEN",
    "last_updated": "2026-04-20T14:00:00",
    "source": "CMS HRRP",
    "notes": "..."
  },
  ...
]
```

### `GET /api/timeseries`
Returns monthly readmission counts for KPI 1 and KPI 2.

**Example response:**
```json
{
  "female_readmission": [{"period": "2130-01", "count": 2}, ...],
  "icu_readmission":    [{"period": "2130-01", "count": 1}, ...]
}
```

### `GET /api/patients`
Returns paginated patient-level records. Supports query parameters:
- `?gender=F` or `?gender=M` — filter by gender
- `?page=1` — page number (50 records per page)

**Example response:**
```json
{
  "data": [
    {
      "subject_id": 10006,
      "gender": "F",
      "anchor_age": 52,
      "admission_count": 3,
      "last_admittime": "2130-05-01T08:00:00",
      "last_admission_type": "EMERGENCY",
      "expired_flag": 0
    }
  ],
  "page": 1,
  "page_size": 50,
  "total_count": 100
}
```

### `GET /api/kpi/<kpi_id>`
Returns full detail for a single KPI including numerator, denominator, formula.

**Example:** `GET /api/kpi/1`

```json
{
  "kpi_id": 1,
  "name": "Female 7-Day Readmission Rate",
  "value": 12.5,
  "numerator": 5,
  "denominator": 40,
  "formula": "Distinct female patients readmitted within 7 days / All distinct female patients",
  "status": "GREEN",
  ...
}
```

### `POST /api/refresh`
Triggers `refresh_all_kpis()` stored procedure. No request body needed.

**Example response:**
```json
{
  "status": "success",
  "message": "refresh_all_kpis completed successfully",
  "timestamp": "2026-04-20T14:05:00"
}
```

### `GET /api/mortality_by_admission_type`
Returns mortality rates grouped by admission type (used by the bar chart).

```json
[
  {
    "admission_type": "EMERGENCY",
    "total_admissions": 400,
    "deaths": 22,
    "mortality_rate": 5.5
  },
  ...
]
```

### `GET /`
Health check.

```json
{"service": "HIT 215 Quality Dashboard API", "status": "running"}
```

---

## KPI Definitions

| KPI | Name | Numerator | Denominator | Direction | Green | Yellow | Red | Source |
|-----|------|-----------|-------------|-----------|-------|--------|-----|--------|
| 1 | Female 7-Day Readmission | Distinct female pts readmitted ≤7d | All distinct female pts | Lower better | < 15% | 15–20% | > 20% | CMS HRRP |
| 2 | ICU 48-Hr Readmission | ICU pts readmitted ≤48h | Total distinct ICU discharges | Lower better | < 5% | 5–8% | > 8% | Critical Care Quality Literature |
| 3 | In-Hospital Mortality | Admissions with `hospital_expire_flag=1` | All inpatient admissions | Lower better | ≤ 3% | 3–5% | > 5% | AHRQ National Hospital Statistics |
| 4 | Elderly Mortality (age>60) | Deaths where `anchor_age > 60` | All admissions (age>60) | Lower better | ≤ 5% | 5–10% | > 10% | AHRQ HCUP Statistics |
| 5 | Avg Female Satisfaction (**SYNTHETIC**) | Sum of scores (synthetic) | Survey count | Higher better | ≥ 85 | 70–84 | < 70 | HCAHPS National Standard |

---

## Known Limitations & Ethical Considerations

### Data Limitations
- **Sample size:** The MIMIC-III demo contains only ~100 patients — results are not statistically robust and cannot be generalized to real hospital populations.
- **Date shifting:** All MIMIC-III dates are shifted forward by a random offset per patient for de-identification. Calendar-year trends do not reflect real-world time periods.
- **No risk adjustment:** KPIs are raw rates without case-mix or severity adjustment (e.g., no APACHE II scores applied). Comparisons across cohorts may reflect acuity differences, not care quality.
- **Missing data:** Some admissions may have null `dischtime` values, reflecting patients still admitted at data cut; these affect LOS and readmission calculations.

### KPI 5 — Satisfaction Score
**KPI 5 is entirely synthetic.** MIMIC-III does not contain any patient satisfaction, HCAHPS, or survey data. The `surveys` table was created with 20 randomly generated scores purely for educational demonstration of how such a KPI would be implemented. These scores do not represent real patient experiences.

### Benchmark Applicability
Benchmark thresholds are sourced from national programs (CMS HRRP, AHRQ, HCAHPS) designed for full hospital populations. Applying these thresholds to a 100-patient demo dataset is methodologically inappropriate for real decisions — this is for educational demonstration only.

### Generalizability
- MIMIC-III is drawn from a single academic medical center (Beth Israel Deaconess Medical Center, Boston, MA).
- ICU populations have higher acuity than general inpatient populations — mortality rates will be higher than general hospital benchmarks.
- Ethnic, geographic, and payer-mix factors present in this dataset may not reflect national averages.

### Ethical Considerations
- No attempt has been made or should be made to re-identify any MIMIC-III patients.
- All analysis is performed on de-identified data per PhysioNet data use agreement requirements.
- Dashboard outputs should never be used to make real clinical or administrative decisions.

---

## Data Source Citation

> Johnson, A., Pollard, T., & Mark, R. (2016). **MIMIC-III Clinical Database Demo** (version 1.4). PhysioNet. https://doi.org/10.13026/C2HM2Q
>
> Johnson, A. E. W., Pollard, T. J., Shen, L., et al. (2016). MIMIC-III, a freely accessible critical care database. *Scientific Data*, 3, 160035. https://doi.org/10.1038/sdata.2016.35
>
> Goldberger, A., Amaral, L., Glass, L., et al. (2000). PhysioBank, PhysioToolkit, and PhysioNet: Components of a new research resource for complex physiologic signals. *Circulation*, 101(23), e215–e220.

---

*This project was developed for academic purposes as part of HIT 215 – Advanced Analytics, Spring 2026, Hofstra University. Not for clinical use.*
