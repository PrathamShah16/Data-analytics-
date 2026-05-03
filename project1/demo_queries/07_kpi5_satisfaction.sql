-- KPI 5: Average Female Patient Satisfaction Score (SYNTHETIC DATA)
-- Source: HCAHPS National Standard
-- Benchmark: GREEN >= 85, YELLOW 70-85, RED < 70
-- ** SYNTHETIC - MIMIC-III has no HCAHPS data **
-- Expected output: ~81.7
USE student_pratham_sowjanya_hiren_project_db;

SELECT
    COUNT(*)                          AS denominator,
    SUM(satisfaction_score)           AS numerator,
    ROUND(AVG(satisfaction_score), 4) AS avg_female_satisfaction
FROM surveys;
