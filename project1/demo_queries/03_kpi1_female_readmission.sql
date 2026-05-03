-- KPI 1: Female 7-Day Readmission Rate
-- Source: CMS HRRP  |  Benchmark: GREEN < 15%, YELLOW 15-20%, RED > 20%
-- Expected output: ~2.64%
USE student_pratham_sowjanya_hiren_project_db;

SELECT
    (SELECT COUNT(DISTINCT a1.subject_id)
     FROM   hu_mimiciii_db.admissions a1
     JOIN   hu_mimiciii_db.admissions a2
            ON  a1.subject_id = a2.subject_id
            AND a2.admittime  > a1.dischtime
            AND a2.admittime <= a1.dischtime + INTERVAL 7 DAY
     JOIN   hu_mimiciii_db.patients p
            ON  a1.subject_id = p.subject_id
     WHERE  p.gender = 'F')                           AS numerator,

    (SELECT COUNT(DISTINCT a.subject_id)
     FROM   hu_mimiciii_db.admissions a
     JOIN   hu_mimiciii_db.patients p
            ON a.subject_id = p.subject_id
     WHERE  p.gender = 'F')                           AS denominator,

    ROUND(
        (SELECT COUNT(DISTINCT a1.subject_id)
         FROM   hu_mimiciii_db.admissions a1
         JOIN   hu_mimiciii_db.admissions a2
                ON  a1.subject_id = a2.subject_id
                AND a2.admittime  > a1.dischtime
                AND a2.admittime <= a1.dischtime + INTERVAL 7 DAY
         JOIN   hu_mimiciii_db.patients p
                ON  a1.subject_id = p.subject_id
         WHERE  p.gender = 'F') * 100.0 /
        (SELECT COUNT(DISTINCT a.subject_id)
         FROM   hu_mimiciii_db.admissions a
         JOIN   hu_mimiciii_db.patients p
                ON a.subject_id = p.subject_id
         WHERE  p.gender = 'F'),
    4) AS female_7day_readmission_pct;
