# KPI Specification Document
## Quality Metric Dashboard — Theme B (Hospital-Wide Quality Performance)

**Course:** HIT 215 — Advanced Analytics, Spring 2026
**Team:** Pratham Shah, Sowjanya, Hiren
**Date:** April 20, 2026

This document provides the formal specification for every KPI displayed on the dashboard, including SQL logic, benchmark citations, inclusion/exclusion criteria, and known limitations. It is the authoritative reference for how each number is computed.

---

## KPI 1 — Female 7-Day Readmission Rate

### Formal Definition
> The percentage of distinct female patients who were readmitted to the hospital within 7 days of a prior discharge, divided by the total distinct female patients with at least one admission.

| Component | Specification |
|---|---|
| Numerator | `COUNT(DISTINCT a1.subject_id)` where `a2.admittime BETWEEN a1.dischtime AND a1.dischtime + 7 days` |
| Denominator | `COUNT(DISTINCT subject_id)` where `gender = 'F'` |
| Unit | Percent (%) |
| Direction | Lower is better |

### Inclusion Criteria
- Patient gender = `'F'`
- Patient has ≥ 1 admission in `hu_mimiciii_db.admissions`

### Exclusion Criteria
- Admissions with NULL `dischtime` (incomplete encounters)
- Same-day transfers within a single encounter (handled by joining distinct `hadm_id`)

### Time Window
**7 days post-discharge.** This is intentionally more conservative than the CMS HRRP standard of 30 days. The 7-day window catches the most preventable, condition-related readmissions (medication misadventure, premature discharge, missed early follow-up).

### SQL Logic
```sql
SELECT
    ROUND(
        100.0 * COUNT(DISTINCT a1.subject_id)
        / NULLIF((SELECT COUNT(DISTINCT subject_id)
                  FROM hu_mimiciii_db.patients
                  WHERE gender = 'F'), 0),
        4
    ) AS rate_pct
FROM hu_mimiciii_db.admissions a1
JOIN hu_mimiciii_db.admissions a2
  ON  a1.subject_id  = a2.subject_id
  AND a2.admittime   > a1.dischtime
  AND a2.admittime  <= a1.dischtime + INTERVAL 7 DAY
JOIN hu_mimiciii_db.patients p
  ON  a1.subject_id  = p.subject_id
WHERE p.gender = 'F';
```

### Benchmark Citation
- **CMS Hospital Readmissions Reduction Program (HRRP)** — Section 3025 of the Affordable Care Act
- HEDIS Plan All-Cause Readmissions (PCR) measure

### Threshold
| Status | Range | Justification |
|---|---|---|
| GREEN | ≤ 15% | Strong national performance per CMS |
| YELLOW | 15–20% | National average band |
| RED | > 20% | CMS penalty zone |

### Limitations
1. 7-day window catches fewer readmissions than the 30-day CMS standard (numbers are not directly comparable to CMS-published rates).
2. No exclusion for planned readmissions (e.g., scheduled chemotherapy cycles), which inflates the rate.
3. No risk adjustment for case mix.

---

## KPI 2 — ICU 48-Hour Readmission Rate

### Formal Definition
> The percentage of distinct ICU patients who were readmitted to ICU within 48 hours of an ICU discharge, divided by total distinct ICU discharges.

| Component | Specification |
|---|---|
| Numerator | `COUNT(DISTINCT i1.subject_id)` where `i2.intime BETWEEN i1.outtime AND i1.outtime + 48 hr` |
| Denominator | `COUNT(DISTINCT subject_id)` from `icustays` |
| Unit | Percent (%) |
| Direction | Lower is better |

### Inclusion Criteria
- Any patient with an ICU stay record in `hu_mimiciii_db.icustays`

### Exclusion Criteria
- ICU stays with NULL `outtime` (still admitted at end of dataset)
- Inter-ICU transfers within a single hospital admission (intentionally **included** because they signal premature step-down)

### Time Window
**48 hours post-ICU discharge.** Aligned with Society of Critical Care Medicine guidelines that flag "bouncebacks" within 48 hours as preventable.

### SQL Logic
```sql
SELECT
    ROUND(
        100.0 * COUNT(DISTINCT i1.subject_id)
        / NULLIF((SELECT COUNT(DISTINCT subject_id)
                  FROM hu_mimiciii_db.icustays), 0),
        4
    ) AS rate_pct
FROM hu_mimiciii_db.icustays i1
JOIN hu_mimiciii_db.icustays i2
  ON  i1.subject_id = i2.subject_id
  AND i2.intime     > i1.outtime
  AND i2.intime    <= i1.outtime + INTERVAL 48 HOUR;
```

### Benchmark Citation
- **Society of Critical Care Medicine** — guidelines on ICU bounceback monitoring
- Critical Care Quality Literature (Halpern, NA, et al.)

### Threshold
| Status | Range |
|---|---|
| GREEN | < 5% |
| YELLOW | 5–8% |
| RED | > 8% |

### Limitations
1. ICU-to-ICU only — does not capture ICU → ward → ICU bouncebacks > 48 h.
2. MIMIC-III ICU population is highly acute (Beth Israel Deaconess Medical Center) — base rate may differ at community hospitals.

---

## KPI 3 — In-Hospital Mortality Rate

### Formal Definition
> The percentage of inpatient admissions that ended in death (`hospital_expire_flag = 1`), divided by total inpatient admissions.

| Component | Specification |
|---|---|
| Numerator | `SUM(hospital_expire_flag)` |
| Denominator | `COUNT(*)` from `admissions` |
| Unit | Percent (%) |
| Direction | Lower is better |

### Inclusion Criteria
- All admissions in `hu_mimiciii_db.admissions`

### Exclusion Criteria
- None (raw, unadjusted)

### Time Window
Full MIMIC-III period (de-identified shifted dates, 2100–2200).

### SQL Logic
```sql
SELECT
    ROUND(SUM(hospital_expire_flag) * 100.0 / COUNT(*), 4) AS mortality_pct
FROM hu_mimiciii_db.admissions;
```

### Benchmark Citation
- **AHRQ National Hospital Statistics**
- National Center for Health Statistics — HCUP National Inpatient Sample

### Threshold
| Status | Range |
|---|---|
| GREEN | ≤ 3% |
| YELLOW | 3–5% |
| RED | > 5% |

### Limitations
1. **No risk adjustment** — MIMIC-III is heavily ICU-weighted, so raw mortality looks elevated vs. national hospital averages.
2. **No DRG stratification** — case mix inflates the rate.
3. Out-of-hospital deaths after discharge are not captured.

---

## KPI 4 — Mortality Rate, Patients Age > 60

### Formal Definition
> Mortality rate restricted to admissions for patients with computed age greater than 60 at admission.

| Component | Specification |
|---|---|
| Numerator | Admissions with `hospital_expire_flag = 1` AND age > 60 |
| Denominator | All admissions where age > 60 |
| Unit | Percent (%) |
| Direction | Lower is better |

### Age Computation
MIMIC-III stores `dob` (not `anchor_age` — that's MIMIC-IV). We compute:
```sql
LEAST(TIMESTAMPDIFF(YEAR, p.dob, a.admittime), 91)
```
The `LEAST(..., 91)` cap exists because MIMIC-III shifts DOB ~300 years for patients > 89 to de-identify them.

### SQL Logic
```sql
SELECT
    ROUND(
        SUM(a.hospital_expire_flag) * 100.0 / COUNT(*),
        4
    ) AS rate_pct
FROM hu_mimiciii_db.admissions a
JOIN hu_mimiciii_db.patients p ON a.subject_id = p.subject_id
WHERE TIMESTAMPDIFF(YEAR, p.dob, a.admittime) > 60;
```

### Benchmark Citation
- AHRQ HCUP National Inpatient Sample — elderly stratification
- CMS Quality Indicators for elderly inpatient care

### Threshold
| Status | Range |
|---|---|
| GREEN | ≤ 5% |
| YELLOW | 5–10% |
| RED | > 10% |

### Limitations
- DOB shift produces some negative TIMESTAMPDIFF values for very-elderly patients; the `LEAST` cap mitigates but does not solve this completely.
- Ages 89–91 are crowded due to the shift, distorting age-stratified analyses.

---

## KPI 5 — Average Female Patient Satisfaction Score `[SYNTHETIC]`

### ⚠️ Synthetic Data Disclaimer
**MIMIC-III contains no patient satisfaction (HCAHPS) data.** The `surveys` table in our project schema was generated with simulated scores ranging 1–100 to demonstrate dashboard capability. **No conclusions about real patient satisfaction can be drawn from this metric.**

### Formal Definition
> Average satisfaction score from synthetic surveys for female patients.

| Component | Specification |
|---|---|
| Numerator | `SUM(satisfaction_score)` from `surveys` table |
| Denominator | `COUNT(*)` of survey responses |
| Unit | Score (0–100) |
| Direction | Higher is better |

### SQL Logic
```sql
SELECT ROUND(AVG(satisfaction_score), 4) AS avg_score
FROM surveys
WHERE patient_gender = 'F';
```

### Benchmark Citation (illustrative)
- **HCAHPS National Standard** (Centers for Medicare & Medicaid Services)

### Threshold
| Status | Range |
|---|---|
| GREEN | ≥ 85 |
| YELLOW | 70–85 |
| RED | < 70 |

### Limitations
1. **Synthetic data only** — does not reflect real patient experience.
2. Demonstration purpose only; not for clinical or operational decision-making.

---

## Refresh Cadence

All five KPIs are recomputed atomically via the `refresh_all_kpis()` stored procedure. Operators can trigger this via:
- **POST `/api/refresh`** — Flask API endpoint
- **`python3 etl.py`** — command-line ETL script
- **Workbench:** `CALL refresh_all_kpis();`

The dashboard auto-refreshes the KPI cards every 5 minutes and on user click of the **Refresh KPIs** button.
