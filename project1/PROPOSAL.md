# Project Proposal — Milestone 1
## Quality Metric Dashboard Using MIMIC-III (Demo)

**Course:** HIT 215 — Advanced Analytics, Spring 2026
**Instructor:** Dr. Steven C. Lindo
**Team:** Pratham Shah, Sowjanya, Hiren
**Database:** `student_pratham_sowjanya_hiren_project_db`
**Date:** April 20, 2026

---

## A. Selected Theme & Audience

### Theme: **B — Hospital-Wide Quality Performance**

### Target User: Chief Medical Officer (CMO) / Quality Department

The CMO is responsible for clinical quality across the entire hospital. They review monthly board-level reports, defend hospital performance to the Board of Directors, and decide which quality-improvement initiatives receive funding and clinical attention. The Quality Department supports the CMO by collecting, validating, and reporting metrics that map to national benchmarks (CMS HRRP, AHRQ HCUP, HCAHPS).

### Decisions This Audience Makes
1. **Resource allocation** — Which service lines or patient populations need a quality-improvement initiative this quarter?
2. **Regulatory readiness** — Are mortality and readmission rates within CMS Value-Based Purchasing target ranges?
3. **Public reporting** — What numbers will be reported to Hospital Compare, state DOH, and the hospital Board?
4. **Risk stratification** — Are vulnerable subgroups (elderly, female readmissions, ICU graduates) trending in the wrong direction?

### Why These KPIs Matter to This Audience
The CMO cannot personally review every chart. They need a **single-pane-of-glass view** that immediately surfaces whether any metric has crossed a benchmark threshold, who is affected, and how the trend looks over time. Color-coded status (GREEN / YELLOW / RED) lets them triage in seconds rather than minutes.

---

## B. Three Primary KPIs (+ 2 Optional)

We implemented **5 KPIs** — 3 primary and 2 optional — exceeding the minimum requirement.

### KPI 1 (Primary) — Female 7-Day Readmission Rate

| Field | Value |
|---|---|
| **Numerator** | Distinct female patients readmitted within 7 days of a prior discharge |
| **Denominator** | All distinct female patients with at least one admission |
| **Inclusion** | Female patients (`patients.gender = 'F'`) with ≥ 1 admission in MIMIC-III |
| **Exclusion** | Patients with no recorded discharge time |
| **Time window** | 7 days post-discharge (more conservative than CMS 30-day standard) |
| **Directionality** | **Lower is better** |
| **Benchmark source** | CMS Hospital Readmissions Reduction Program (HRRP) |
| **Threshold** | ≤ 15% GREEN, 15–20% YELLOW, > 20% RED |

### KPI 2 (Primary) — ICU 48-Hour Readmission Rate

| Field | Value |
|---|---|
| **Numerator** | Distinct ICU patients readmitted to ICU within 48 hours of ICU discharge |
| **Denominator** | Total distinct ICU discharges |
| **Inclusion** | All ICU stays in `icustays` table |
| **Exclusion** | ICU stays with no recorded out-time |
| **Time window** | 48 hours post-ICU discharge |
| **Directionality** | **Lower is better** |
| **Benchmark source** | Society of Critical Care Medicine; critical care quality literature |
| **Threshold** | < 5% GREEN, 5–8% YELLOW, > 8% RED |

### KPI 3 (Primary) — In-Hospital Mortality Rate

| Field | Value |
|---|---|
| **Numerator** | Admissions where `hospital_expire_flag = 1` |
| **Denominator** | Total inpatient admissions |
| **Inclusion** | All admissions in `admissions` table |
| **Exclusion** | None |
| **Time window** | Full MIMIC-III demo period (2100–2200 shifted dates) |
| **Directionality** | **Lower is better** |
| **Benchmark source** | AHRQ National Hospital Statistics; National Center for Health Statistics |
| **Threshold** | ≤ 3% GREEN, 3–5% YELLOW, > 5% RED |

### KPI 4 (Optional) — Mortality Rate, Patients Age > 60

| Field | Value |
|---|---|
| **Numerator** | Admissions ending in death where computed age > 60 |
| **Denominator** | Total admissions for patients with computed age > 60 |
| **Age computation** | `LEAST(TIMESTAMPDIFF(YEAR, p.dob, a.admittime), 91)` — capped at 91 because MIMIC-III shifts DOB ~300 yrs for de-identification |
| **Directionality** | **Lower is better** |
| **Benchmark source** | AHRQ HCUP National Inpatient Sample; CMS quality statistics |
| **Threshold** | ≤ 5% GREEN, 5–10% YELLOW, > 10% RED |

### KPI 5 (Optional) — Average Female Patient Satisfaction Score `[SYNTHETIC]`

| Field | Value |
|---|---|
| **Numerator** | Sum of satisfaction scores from synthetic surveys table |
| **Denominator** | Total survey responses |
| **Directionality** | **Higher is better** |
| **Benchmark source** | HCAHPS National Standard (CMS) |
| **Threshold** | ≥ 85 GREEN, 70–85 YELLOW, < 70 RED |
| **⚠️ Critical Note** | **This data is fully synthetic.** MIMIC-III contains no HCAHPS or patient satisfaction data. The `surveys` table was created with simulated scores for educational demonstration only. These values do not represent real patient responses. |

---

## C. Data Mapping Plan

### MIMIC-III Tables Used
We consume from the Hofstra-hosted `hu_mimiciii_db` schema:

| MIMIC-III Table | Columns Used | Purpose |
|---|---|---|
| `patients` | `subject_id`, `gender`, `dob`, `dod` | Demographics, age computation |
| `admissions` | `subject_id`, `hadm_id`, `admittime`, `dischtime`, `admission_type`, `hospital_expire_flag` | Readmission windows, mortality, admission-type analysis |
| `icustays` | `subject_id`, `icustay_id`, `intime`, `outtime` | ICU readmission detection |

### Derived Variables
- **`age`** — derived from `TIMESTAMPDIFF(YEAR, p.dob, a.admittime)`, capped at 91
- **`readmit_within_7day`** — boolean flag from self-join on `admissions`
- **`icu_readmit_within_48hr`** — boolean flag from self-join on `icustays`

### Data Limitations Identified
1. **MIMIC-III dates are shifted** ~100 years forward (range 2100–2200) for HIPAA de-identification — affects time-series x-axis labels.
2. **No HCAHPS data** — patient satisfaction is fully synthetic.
3. **MIMIC-III demo subset only** — ~100 patients, not full MIMIC-III (~46k patients).
4. **Single-hospital dataset** (Beth Israel Deaconess Medical Center, ICU-focused) — limits generalizability to other hospital types.
5. **Ages > 89 shifted ~300 years** — we cap at 91 to avoid implausible values.
6. **No risk adjustment** — mortality rates are raw, not case-mix-adjusted.

---

## D. Database Architecture Plan

### Schema Design (Local Project Database)

```
student_pratham_sowjanya_hiren_project_db
├── Tables (derived KPI storage)
│   ├── kpi_female_readmission_7day  (kpi_id, value, num, denom, computed_at)
│   ├── kpi_icu_readmission_48hr      (kpi_id, value, num, denom, computed_at)
│   ├── kpi_inhosp_mortality          (kpi_id, value, num, denom, computed_at)
│   ├── kpi_mortality_age60           (kpi_id, value, num, denom, computed_at)
│   ├── kpi_female_satisfaction       (kpi_id, value, num, denom, computed_at)
│   ├── surveys                       (synthetic HCAHPS)
│   └── dashboard_kpi_summary         (one row per KPI for fast UI fetch)
├── Views
│   ├── v_female_satisfaction
│   └── v_kpi_summary
└── Stored Procedures
    └── refresh_all_kpis()  -- recomputes every KPI atomically in one transaction
```

### Indexing Strategy
| Index | Columns | Reason |
|---|---|---|
| PK | `kpi_id` on each KPI table | Primary lookup |
| `idx_kpi_summary_id` | `kpi_id` on summary table | Single-KPI fetch |
| `idx_kpi_summary_status` | `threshold_status` | Future: filter "show only RED KPIs" |
| `idx_surveys_subject` | `subject_id` on surveys | Future patient-level joins |

We do NOT add indexes on `hu_mimiciii_db.*` tables (read-only, no permission to alter that schema).

### Why Stored Procedure?
A single `CALL refresh_all_kpis()` recomputes all 5 KPIs inside one transaction. This guarantees:
- **Atomicity** — either all KPIs update or none do (no partial UI state)
- **Reproducibility** — the SQL logic lives in one auditable place
- **Performance** — fewer round-trips than 5 separate Python queries

---

## Technical Check Requirement (Demonstrated)

- ✅ **MySQL 8.0.42 installed and running** on Hofstra `hu_apollodb` (10.22.12.71)
- ✅ **MIMIC-III demo data successfully loaded** into `hu_mimiciii_db` (provided by instructor)
- ✅ **Validated SQL query** computing KPI 3 (in-hospital mortality):

```sql
SELECT
    SUM(CASE WHEN hospital_expire_flag = 1 THEN 1 ELSE 0 END) AS deaths,
    COUNT(*)                                                   AS total_admissions,
    ROUND(SUM(CASE WHEN hospital_expire_flag = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2)
        AS mortality_rate_pct
FROM hu_mimiciii_db.admissions;
-- Result: 9.93%  (5,854 deaths / 58,976 admissions)
```

This 9.93% sits in our RED threshold band, indicating opportunity for case-mix-adjusted follow-up analysis.
