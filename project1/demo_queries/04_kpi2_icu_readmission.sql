-- KPI 2: ICU 48-Hour Readmission Rate
-- Source: SCCM Critical Care Quality Literature
-- Benchmark: GREEN < 5%, YELLOW 5-8%, RED > 8%
-- Expected output: ~2.23%
USE student_pratham_sowjanya_hiren_project_db;

SELECT
    (SELECT COUNT(DISTINCT i1.subject_id)
     FROM   hu_mimiciii_db.icustays i1
     JOIN   hu_mimiciii_db.icustays i2
            ON  i1.subject_id = i2.subject_id
            AND i2.intime     > i1.outtime
            AND i2.intime    <= i1.outtime + INTERVAL 48 HOUR)  AS numerator,

    (SELECT COUNT(DISTINCT subject_id)
     FROM   hu_mimiciii_db.icustays)                            AS denominator,

    ROUND(
        (SELECT COUNT(DISTINCT i1.subject_id)
         FROM   hu_mimiciii_db.icustays i1
         JOIN   hu_mimiciii_db.icustays i2
                ON  i1.subject_id = i2.subject_id
                AND i2.intime     > i1.outtime
                AND i2.intime    <= i1.outtime + INTERVAL 48 HOUR) * 100.0 /
        (SELECT COUNT(DISTINCT subject_id)
         FROM   hu_mimiciii_db.icustays),
    4) AS icu_48hr_readmission_pct;
