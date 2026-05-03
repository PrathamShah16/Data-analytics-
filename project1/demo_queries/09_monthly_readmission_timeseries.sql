-- Monthly female 7-day readmissions (drives the time-series chart)
USE student_pratham_sowjanya_hiren_project_db;

SELECT DATE_FORMAT(a1.admittime, '%Y-%m')   AS month,
       COUNT(DISTINCT a1.subject_id)         AS readmitted_patients
FROM   hu_mimiciii_db.admissions a1
JOIN   hu_mimiciii_db.admissions a2
       ON  a1.subject_id = a2.subject_id
       AND a2.admittime  > a1.dischtime
       AND a2.admittime <= a1.dischtime + INTERVAL 7 DAY
JOIN   hu_mimiciii_db.patients p
       ON  a1.subject_id = p.subject_id
WHERE  p.gender = 'F'
GROUP BY DATE_FORMAT(a1.admittime, '%Y-%m')
ORDER BY month;
