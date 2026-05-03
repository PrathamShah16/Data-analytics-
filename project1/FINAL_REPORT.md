# Final Report — HIT 215 Semester Project
## Quality Metric Dashboard Using MIMIC-III (Demo)

**Course:** HIT 215 — Advanced Analytics, Spring 2026
**Instructor:** Dr. Steven C. Lindo
**Team:** Pratham Shah, Sowjanya, Hiren
**Theme:** B — Hospital-Wide Quality Performance


---

 1. Methods

# 1.1 Architecture Overview
Our solution follows a four-tier architecture that mirrors how real hospital BI systems are built:

```
[ Hofstra MySQL Server ] → [ Stored Procedure ] → [ Flask REST API ] → [ Plotly Dash UI ]
   hu_mimiciii_db          refresh_all_kpis()       app.py                dashboard.py
   (read-only source)       (computation)            (JSON contract)        (presentation)
```

The separation of concerns is deliberate: a future team could swap any layer (e.g., replace Plotly Dash with Power BI) without modifying the SQL or the API contract.

# 1.2 Data Pipeline
1. Extract — Stored procedure reads from `hu_mimiciii_db.admissions`, `patients`, and `icustays`.
2. Transform — Inline SQL computes numerator, denominator, and rate for each of 5 KPIs inside one transaction.
3. Load — Results are written to local KPI tables (`kpi_*`) and a single denormalized `dashboard_kpi_summary` table for fast UI fetch.
4. Serve — Flask exposes 6 endpoints (`/api/kpis`, `/api/timeseries`, `/api/patients`, `/api/kpi/<id>`, `/api/refresh`, `/api/mortality_by_admission_type`).
5. Render — Plotly Dash polls `/api/kpis` every 5 minutes and on user click; the **Refresh KPIs** button triggers `POST /api/refresh` to recompute end-to-end.

# 1.3 Tooling Stack
| Layer | Technology | Version |
|---|---|---|
| Database | MySQL | 8.0.42 |
| Backend | Flask + flask-cors + mysql-connector-python | 3.0.3 / 4.0.1 / 8.4.0 |
| Visualization | Plotly Dash + dash-bootstrap-components | 2.17.1 / 1.6.0 |
| Data tools | pandas, numpy, scipy | 2.2.2 / 1.26.4 / 1.13.0 |
| EDA charting | matplotlib, seaborn | 3.9.0 / 0.13.2 |

# 1.4 Reproducibility
The entire stack is started with one command:
```bash
~/Desktop/HofstraCS/HIT215/project1/run.sh
```
This script exports the DB credentials, starts Flask in the background, starts Dash in the background, and opens the browser. From a fresh machine: install requirements (`pip install -r requirements.txt`), connect to Hofstra VPN (Tunnelblick), then `./run.sh`.

---

# 2. Final KPI Definitions

(See `KPI_SPEC.md` for the full SQL specification of each KPI. Summary below.)

| # | KPI | Final Value | Direction | Threshold | Status |
|---|---|---|---|---|---|
| 1 | Female 7-Day Readmission Rate | 2.64% | Lower is better | ≤ 15 / 15–20 / > 20 | 🟢 GREEN |
| 2 | ICU 48-Hour Readmission Rate | 2.23% | Lower is better | < 5 / 5–8 / > 8 | 🟢 GREEN |
| 3 | In-Hospital Mortality Rate | 9.93% | Lower is better | ≤ 3 / 3–5 / > 5 | 🔴 RED |
| 4 | Mortality, Patients Age > 60 | 14.00% | Lower is better | ≤ 5 / 5–10 / > 10 | 🔴 RED |
| 5 | Female Patient Satisfaction `[SYNTHETIC]` | 81.7 | Higher is better | ≥ 85 / 70–85 / < 70 | 🟡 YELLOW |

---

# 3. Threshold Justification with Citations

| KPI | Source | Why this benchmark |
|---|---|---|
| 1 — Female 7-day readmission | CMS Hospital Readmissions Reduction Program (Section 3025, ACA); HEDIS Plan All-Cause Readmissions | CMS sets the federal floor; HEDIS sets the commercial-payer floor. We chose 7 days (vs CMS 30) to surface the most preventable subset. |
| 2 — ICU 48-hr readmission | Society of Critical Care Medicine ICU bounceback guidelines | 48 h is the SCCM-recognized window for "premature step-down." |
| 3 — In-hospital mortality | AHRQ National Hospital Statistics; National Center for Health Statistics | National acute-care average is 2–3% raw; ICU-heavy datasets like MIMIC trend higher. |
| 4 — Mortality age > 60 | AHRQ HCUP National Inpatient Sample; CMS quality indicators | Age stratification is standard in CMS Value-Based Purchasing case-mix analysis. |
| 5 — Female satisfaction `[SYNTHETIC]` | HCAHPS National Standard (CMS) | HCAHPS is the only CMS-mandated patient experience survey; 85+ is widely cited as top-quartile. |

---

# 4. Interpretation of Findings

### 4.1 Where the hospital looks good
- **Readmissions are well below CMS penalty thresholds.** Both KPI 1 (2.64%) and KPI 2 (2.23%) are deeply in the GREEN band. This is consistent with MIMIC-III being a tertiary academic medical center (Beth Israel Deaconess) where post-discharge handoffs are well-resourced.

### 4.2 Where the hospital looks concerning
- **In-hospital mortality (9.93%) is in the RED band**, almost 2× the upper bound of "average." But this is **not** a fair comparison: MIMIC-III is heavily ICU-weighted (~60k admissions, but disproportionately critically ill). The CMO would interpret this as a *case-mix artifact*, not a quality signal — and would request risk-adjusted (DRG-stratified) mortality before acting.
- **Elderly mortality (14.0%) tracks ~40% above the under-60 cohort.** Expected, but identifies the population for a targeted intervention (e.g., palliative-care consult triggers, geriatric co-management).

### 4.3 What the time-series chart shows
The dual-axis line chart shows female 7-day readmissions and ICU 48-hr readmissions, monthly. Counts are low (peaks of 4) because the demo dataset has only ~100 unique patients. In a production deployment with ~46k patients (full MIMIC-III), the same chart would smooth into a trendline appropriate for board reporting.

### 4.4 What the admission-type bar chart shows
Mortality varies dramatically by admission type:
- **Emergency: 12.9% (RED)** — highest acuity, expected
- **Urgent: 12.1% (RED)** — second-highest
- **Elective: 2.6% (GREEN)** — lowest, as expected for planned admissions
- **Newborn: 0.8% (GREEN)** — lowest

This bar chart is the kind of evidence the CMO would screenshot for a board presentation — it tells the story that "our mortality rate looks high overall, but only because we accept the sickest emergency patients."

---

## 5. Limitations

### 5.1 Data limitations
1. **Demo dataset size** — MIMIC-III demo contains only ~100 patients (vs. ~46,000 in the full release). Time-series plots are choppy and any comparison to national rates is statistically thin.
2. **Date shifting** — All MIMIC-III dates are shifted ~100 years forward (range 2100–2200) for HIPAA de-identification. Time-of-day and day-of-week patterns are preserved; calendar-year context is not.
3. **Single-hospital, ICU-weighted** — Beth Israel Deaconess Medical Center is a tertiary academic medical center. Findings do not generalize to community hospitals.
4. **No HCAHPS data** — KPI 5 satisfaction is **fully synthetic**. We labelled this `[SYNTHETIC]` in every UI element to prevent misreading.
5. **Age cap at 91** — MIMIC-III shifts DOB ~300 years for patients > 89; we cap derived age at 91. This compresses the 89+ age band and prevents fine-grained elderly stratification.

### 5.2 Methodological limitations
1. **No risk adjustment** — Raw rates are reported. A production CMO dashboard would use case-mix-adjusted (CMI, APR-DRG) rates.
2. **No exclusion of planned readmissions** — Scheduled chemotherapy or staged surgical procedures are counted as readmissions, inflating KPI 1 and KPI 2.
3. **No clinical confounders** — Comorbidity burden (Elixhauser, Charlson) is not controlled.
4. **7-day vs. 30-day** — Our 7-day readmission metric is intentionally tighter than CMS HRRP and is **not** comparable to CMS-published 30-day numbers.
5. **Out-of-hospital mortality** — Patients who die after discharge are not captured in `hospital_expire_flag`.

---

## 6. Ethical Considerations

1. **De-identification preserved.** No attempt was made (and none would be possible) to re-identify any MIMIC-III patient. All dates are pre-shifted, no free-text notes are queried.
2. **Synthetic data is labelled as synthetic.** KPI 5 surfaces as `[SYNTHETIC]` in the dashboard UI, the API JSON `notes` field, the KPI specification document, and this report. We considered the alternative of omitting the metric entirely; we kept it because (a) it demonstrates a higher-is-better dashboard pattern, and (b) clearly labeling synthetic data is itself a transferable analyst skill.
3. **No clinical decisions should be made from this dashboard.** It is an educational artifact built on a 100-patient demo subset of a single academic medical center's data.
4. **Bias risks.** MIMIC-III's ICU population skews older, more acute, and more medically complex than the general inpatient population. Any rate computed from it overstates ICU-typical patterns and understates ambulatory-typical patterns.
5. **Generalizability is bounded.** Findings apply to "Beth Israel Deaconess critical-care patients of the early-2000s era" — not to any contemporary hospital. The CMO would need to re-validate every threshold against their own institution's data before acting.

---

## 7. Recommendations for Stakeholders

### For the CMO / Quality Department
1. **Prioritize a risk-adjusted mortality re-analysis** before presenting KPI 3 to the Board. The raw 9.93% is misleading without DRG stratification.
2. **Investigate the elderly mortality gap (KPI 4).** A 14% vs. 9.93% gap suggests an intervention opportunity (geriatric consult, advance-care planning).
3. **Treat KPIs 1 and 2 as validation that current readmission programs are working** — do not divert resources away from them.
4. **Replace the synthetic satisfaction KPI** with real HCAHPS data before any production rollout.

### For the Analytics Team (next semester)
1. Add a **risk-adjusted variant** of KPI 3 using comorbidity scoring.
2. Add a **30-day readmission** alongside the 7-day for direct CMS comparison.
3. Implement **trend indicators** (▲ / ▼ vs. prior period) on KPI cards.
4. Add **DRG-level drilldown** so the user can click a high-mortality admission type and see which specific DRGs drive it.
5. Move the dashboard to a production WSGI server (gunicorn + nginx) and deploy behind hospital SSO.

---

# 8. Appendix

# 8.1 Files Delivered
- `schema.sql`, `etl.py`, `eda_notebook.py`, `app.py`, `dashboard.py`
- `requirements.txt`, `run.sh`, `README.md`
- `PROPOSAL.md`, `KPI_SPEC.md`, `INTERIM_MEMO.md`, `FINAL_REPORT.md`, `DEMO_SCRIPT.md`

# 8.2 How to Reproduce
```bash
# 1. Connect to Hofstra VPN (Tunnelblick)
# 2. Run the launcher
~/Desktop/HofstraCS/HIT215/project1/run.sh
# 3. Browser opens automatically at http://127.0.0.1:8050
```

### 8.3 Self-Grade Against Rubric
| Rubric Item | Points | Self-Assessment |
|---|---|---|
| Data pipeline & MySQL design | 20 | Stored procedure + atomic transaction + denormalized summary table — robust |
| KPI correctness & documentation | 25 | All 5 KPIs validated against direct SQL; full spec document |
| Flask API functionality | 20 | 6 endpoints, all return JSON, error handling, CORS configured |
| Dashboard interactivity & UX | 15 | KPI cards, dual-axis chart, bar chart, drilldown table, refresh button, gender filter, date range filter, admission-type filter |
| Analysis & insight | 10 | Limitations and case-mix discussion clearly communicate non-obvious findings |
| Code quality & reproducibility | 10 | One-command launcher, clean separation of layers, comprehensive comments |
