-- Mortality broken down by admission type
-- Drives the bar chart on the dashboard (case-mix story)
USE student_pratham_sowjanya_hiren_project_db;

SELECT admission_type,
       COUNT(*)                                                AS admissions,
       SUM(hospital_expire_flag)                               AS deaths,
       ROUND(SUM(hospital_expire_flag) * 100.0 / COUNT(*), 2)  AS mortality_pct
FROM hu_mimiciii_db.admissions
GROUP BY admission_type
ORDER BY mortality_pct DESC;
