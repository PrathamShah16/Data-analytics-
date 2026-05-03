# Interim Memo — Milestone 2
## Quality Metric Dashboard Project Update

**To:** Dr. Steven C. Lindo
**From:** Pratham Shah, Sowjanya, Hiren
**Course:** HIT 215 — Advanced Analytics, Spring 2026
**Date:** April 20, 2026
**Re:** Backend & data-pipeline functional checkpoint

---

## 1. Summary of Findings So Far

The data pipeline, MySQL backend, Flask API, and a preliminary Plotly dashboard are all **fully functional and validated end-to-end** against the live Hofstra-hosted MIMIC-III demo schema (`hu_mimiciii_db`).

All five KPIs are computed via a single transactional stored procedure (`refresh_all_kpis()`) and read by the Flask API. The dashboard pulls live JSON from the API and renders KPI cards, a dual-axis time-series chart, an admission-type mortality bar chart, and a paginated patient drilldown table.

### Current KPI Values (computed 2026-04-20 20:33)

| KPI | Value | Status | Numerator / Denominator |
|---|---|---|---|
| Female 7-Day Readmission Rate | **2.64%** | GREEN | 539 / 20,399 |
| ICU 48-Hour Readmission Rate | **2.23%** | GREEN | (computed) |
| In-Hospital Mortality Rate | **9.93%** | RED | 5,854 / 58,976 |
| Mortality Rate, Age > 60 | **14.00%** | RED | 4,243 / 30,305 |
| Female Patient Satisfaction (synthetic) | **81.7** | YELLOW | — |

---

## 2. Deviations From Original KPI Plan

The original Theme B suggestions in the project brief were 30-day readmission, median LOS, and in-hospital mortality. Our final KPI mix differs intentionally:

| Original | Final | Reason |
|---|---|---|
| 30-day readmission (all patients) | **7-day readmission (female-only)** | The CMO already sees CMS 30-day numbers monthly. A tighter 7-day window for the female cohort surfaces preventable bouncebacks the CMS measure obscures. |
| Median Length of Stay | **ICU 48-hr readmission** | LOS in the demo dataset is dominated by long ICU stays and is not actionable at the CMO level without DRG stratification (out of scope). The ICU bounceback metric ties directly to a single intervention the CMO can fund. |
| In-hospital mortality | **In-hospital mortality** ✅ | Kept as-is. |
| (added) | **Mortality, age > 60** | Elderly patients drive the bulk of inpatient mortality; this stratification is what the CMO would actually look at next. |
| (added) | **Female satisfaction (synthetic)** | Demonstrates dashboard capability for a higher-is-better KPI and a non-technical audience. Clearly labelled `[SYNTHETIC]` in every UI surface. |

We notified the team early in Week 2 about this pivot and confirmed it remained within the scope of "Hospital-Wide Quality Performance."

---

## 3. Data Quality Challenges Encountered

### 3.1 Wrong schema name assumption
The `mimiciii` schema name we initially coded against does not exist on the Hofstra server. The actual schema is **`hu_mimiciii_db`** (discovered via `information_schema.tables`). Fixed across all four Python files and `schema.sql` via global replacement.

### 3.2 MIMIC-III vs. MIMIC-IV column names
Our first KPI 4 implementation used `patients.anchor_age` — that column only exists in MIMIC-IV. MIMIC-III has `dob` instead. We rewrote the age computation to:
```sql
LEAST(TIMESTAMPDIFF(YEAR, p.dob, a.admittime), 91)
```
The `LEAST(..., 91)` cap is required because MIMIC-III shifts DOB ~300 years for patients > 89 to de-identify them.

### 3.3 TIMESTAMP vs. DATETIME
The `surveys.survey_date` column was originally typed as `TIMESTAMP`. MIMIC-III shifted dates exceed 2038 (the TIMESTAMP maximum), causing Error 1292 on every insert. Changed to `DATETIME`.

### 3.4 Cross-schema view permissions
We initially planned to materialize KPIs as views referencing `hu_mimiciii_db.*`. The `hu_student` user lacks `SELECT WITH GRANT OPTION` on that schema, so view creation failed (Error 1142). Solution: moved all KPI SQL into the `refresh_all_kpis()` stored procedure, which only requires basic SELECT privilege at execution time.

### 3.5 macOS port-5000 conflict
On macOS Sonoma+, AirPlay Receiver listens on port 5000 (IPv6 `[::1]:5000`). Flask binds only to IPv4 `127.0.0.1:5000`. Calls to `localhost:5000` resolved to AirPlay first and returned HTTP 403. Fixed by changing `API_BASE` in `dashboard.py` to `http://127.0.0.1:5000` (forces IPv4).

### 3.6 Last-admit string vs. datetime
`mysql-connector-python` returned `last_admittime` as a `str` rather than `datetime` in some cases, causing `AttributeError: 'str' object has no attribute 'isoformat'` in the `/api/patients` endpoint. Fixed with a `hasattr(..., "isoformat")` guard.

---

## 4. Performance Observations

- `refresh_all_kpis()` completes in **< 4 seconds** on the live Hofstra server (full recompute of all 5 KPIs).
- `/api/kpis` returns in ~50 ms (reads from local `dashboard_kpi_summary` table — 5 rows).
- `/api/timeseries` is the slowest endpoint at ~600 ms because it executes two self-joins on `admissions` and `icustays`. Acceptable for a 5-minute auto-refresh cadence.
- `/api/patients` is paginated (50 per page) and returns in ~200 ms.

No further indexing on the local schema is needed at this time; the bottleneck is read-only joins against `hu_mimiciii_db`, which we cannot index.

---

## 5. Files Delivered

| File | Purpose | Status |
|---|---|---|
| `schema.sql` | Database, tables, stored procedure | ✅ Tested in Workbench |
| `etl.py` | ETL — calls stored procedure, prints validation report | ✅ Tested |
| `eda_notebook.py` | Exploratory analysis (matplotlib/seaborn/scipy) | ✅ Runs end-to-end |
| `app.py` | Flask REST API on port 5000 | ✅ All 6 endpoints return 200 |
| `dashboard.py` | Plotly Dash dashboard on port 8050 | ✅ Live data confirmed |
| `requirements.txt` | Python dependencies | ✅ |
| `run.sh` | One-command launcher | ✅ |
| `README.md` | Setup instructions | ✅ |

---

## 6. Next Steps for Milestone 3

- Add **trend indicator** (▲ / ▼ vs. prior period) to KPI cards.
- Add **date range filter** to the time-series chart.
- Add **admission-type cohort filter** (currently only filtered by gender).
- Write the 3–5 page **Final Report** with limitations discussion and recommendations.
- Record a **5–7 minute demo video** OR present live.
- Push code to a **public Git repository** with a comprehensive README.

No blockers anticipated.
