-- KPI 4: Mortality Rate for Patients Age > 60
-- Source: AHRQ HCUP Statistics
-- Benchmark: GREEN <= 5%, YELLOW 5-10%, RED > 10%
-- Age computed via TIMESTAMPDIFF(YEAR, p.dob, a.admittime)
-- Expected output: ~14.00%
USE student_pratham_sowjanya_hiren_project_db;

SELECT
    SUM(CASE WHEN a.hospital_expire_flag = 1 THEN 1 ELSE 0 END)       AS numerator,
    COUNT(*)                                                          AS denominator,
    ROUND(
        SUM(CASE WHEN a.hospital_expire_flag = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
    4) AS mortality_over60_pct
FROM hu_mimiciii_db.admissions a
JOIN hu_mimiciii_db.patients   p ON a.subject_id = p.subject_id
WHERE TIMESTAMPDIFF(YEAR, p.dob, a.admittime) > 60;
