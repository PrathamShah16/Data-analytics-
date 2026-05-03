-- KPI 3: In-Hospital Mortality Rate (all admissions)
-- Source: AHRQ National Hospital Statistics
-- Benchmark: GREEN <= 3%, YELLOW 3-5%, RED > 5%
-- Expected output: ~9.93%
USE student_pratham_sowjanya_hiren_project_db;

SELECT
    SUM(hospital_expire_flag)                                       AS numerator,
    COUNT(*)                                                        AS denominator,
    ROUND(SUM(hospital_expire_flag) * 100.0 / COUNT(*), 4)          AS mortality_pct
FROM hu_mimiciii_db.admissions;
