DROP DATABASE IF EXISTS student_pratham_sowjanya_hiren_project_db;

CREATE DATABASE student_pratham_sowjanya_hiren_project_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE student_pratham_sowjanya_hiren_project_db;


CREATE TABLE IF NOT EXISTS kpi_female_readmission_7day (
    kpi_id          INT             NOT NULL AUTO_INCREMENT,
    kpi_value       DECIMAL(10, 4)  NOT NULL,
    numerator       INT             NOT NULL,
    denominator     INT             NOT NULL,
    computed_at     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (kpi_id)
) ENGINE=InnoDB;

CREATE INDEX idx_kpi1_computed_at
    ON kpi_female_readmission_7day (computed_at);


CREATE TABLE IF NOT EXISTS kpi_icu_readmission_48hr (
    kpi_id          INT             NOT NULL AUTO_INCREMENT,
    kpi_value       DECIMAL(10, 4)  NOT NULL,
    numerator       INT             NOT NULL,
    denominator     INT             NOT NULL,
    computed_at     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (kpi_id)
) ENGINE=InnoDB;

CREATE INDEX idx_kpi2_computed_at
    ON kpi_icu_readmission_48hr (computed_at);


CREATE TABLE IF NOT EXISTS kpi_neonatal_mortality (
    kpi_id          INT             NOT NULL AUTO_INCREMENT,
    kpi_value       DECIMAL(10, 4)  NOT NULL,
    numerator       INT             NOT NULL,
    denominator     INT             NOT NULL,
    computed_at     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (kpi_id)
) ENGINE=InnoDB;

CREATE INDEX idx_kpi3_computed_at
    ON kpi_neonatal_mortality (computed_at);


CREATE TABLE IF NOT EXISTS kpi_elderly_comorbid_mortality (
    kpi_id          INT             NOT NULL AUTO_INCREMENT,
    kpi_value       DECIMAL(10, 4)  NOT NULL,
    numerator       INT             NOT NULL,
    denominator     INT             NOT NULL,
    computed_at     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (kpi_id)
) ENGINE=InnoDB;

CREATE INDEX idx_kpi4_computed_at
    ON kpi_elderly_comorbid_mortality (computed_at);


CREATE TABLE IF NOT EXISTS claims (
    claim_id        INT             NOT NULL AUTO_INCREMENT,
    hadm_id         INT             NOT NULL,
    billed_amount   DECIMAL(10, 2)  NOT NULL,
    paid_amount     DECIMAL(10, 2)  NOT NULL,
    is_denied       TINYINT(1)      NOT NULL DEFAULT 0,
    denial_reason   VARCHAR(80),
    claim_date      DATETIME        NOT NULL DEFAULT '2150-01-01 00:00:00',
    PRIMARY KEY (claim_id),
    CONSTRAINT chk_paid_le_billed CHECK (paid_amount <= billed_amount)
) ENGINE=InnoDB;

CREATE INDEX idx_claims_hadm_id ON claims (hadm_id);
CREATE INDEX idx_claims_denied  ON claims (is_denied);


INSERT INTO claims (hadm_id, billed_amount, paid_amount, is_denied, denial_reason) VALUES
(142345, 12500.00, 11200.00, 0, NULL),
(137543,  8400.00,  6700.00, 0, NULL),
(120389, 23000.00,     0.00, 1, 'Pre-authorization missing'),
(132246,  4200.00,  4200.00, 0, NULL),
(114792, 17800.00, 14900.00, 0, NULL),
(131543,  9100.00,     0.00, 1, 'Coding error'),
(148973, 33200.00, 28400.00, 0, NULL),
(129387,  6500.00,  6500.00, 0, NULL),
(143892, 15700.00, 12300.00, 0, NULL),
(117234, 28000.00,     0.00, 1, 'Out of network'),
(139456,  7800.00,  7800.00, 0, NULL),
(124678, 19400.00, 17200.00, 0, NULL),
(153421, 41200.00, 36800.00, 0, NULL),
(128934, 10500.00,     0.00, 1, 'Duplicate claim'),
(141267,  5600.00,  5600.00, 0, NULL),
(135789, 22300.00, 18900.00, 0, NULL),
(119345, 13700.00, 12100.00, 0, NULL),
(147832,  8900.00,     0.00, 1, 'Documentation incomplete'),
(126543, 16200.00, 14500.00, 0, NULL),
(138921, 24800.00, 21300.00, 0, NULL),
(145672, 11400.00, 10200.00, 0, NULL),
(151234, 35100.00, 30700.00, 0, NULL),
(122389,  9800.00,     0.00, 1, 'Service not covered'),
(133456, 18600.00, 16100.00, 0, NULL),
(140987, 27300.00, 24500.00, 0, NULL),
(146521, 12000.00, 10800.00, 0, NULL),
(155789, 31800.00, 28200.00, 0, NULL),
(127893,  6700.00,  6700.00, 0, NULL),
(134521, 14900.00, 13200.00, 0, NULL),
(149876, 21500.00,     0.00, 1, 'Eligibility lapse'),
(118765,  8300.00,  8300.00, 0, NULL),
(125478, 17100.00, 15400.00, 0, NULL),
(130987, 26400.00, 23100.00, 0, NULL),
(144567, 11900.00, 10600.00, 0, NULL),
(152348, 38700.00, 33500.00, 0, NULL),
(123876,  7400.00,  7400.00, 0, NULL),
(136543, 19200.00,     0.00, 1, 'Untimely filing'),
(142876, 13500.00, 12000.00, 0, NULL),
(148321, 25800.00, 22600.00, 0, NULL),
(116789,  9200.00,  9200.00, 0, NULL),
(128765, 16800.00, 14900.00, 0, NULL),
(154321, 32400.00, 28900.00, 0, NULL),
(139812, 10700.00, 10700.00, 0, NULL),
(127543, 18400.00, 16200.00, 0, NULL),
(146789, 24100.00,     0.00, 1, 'Medical necessity not met'),
(133987, 12600.00, 11300.00, 0, NULL),
(150621, 29500.00, 26100.00, 0, NULL),
(121456,  8100.00,  8100.00, 0, NULL),
(137698, 15300.00, 13700.00, 0, NULL),
(143256, 22700.00, 19800.00, 0, NULL);


CREATE TABLE IF NOT EXISTS kpi_claims_denial (
    kpi_id          INT             NOT NULL AUTO_INCREMENT,
    kpi_value       DECIMAL(10, 4)  NOT NULL,
    numerator       INT             NOT NULL,
    denominator     INT             NOT NULL,
    computed_at     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (kpi_id)
) ENGINE=InnoDB;

CREATE INDEX idx_kpi5_computed_at ON kpi_claims_denial (computed_at);


CREATE TABLE IF NOT EXISTS kpi_claims_leakage (
    kpi_id          INT             NOT NULL AUTO_INCREMENT,
    kpi_value       DECIMAL(10, 4)  NOT NULL,
    numerator       DECIMAL(14, 2)  NOT NULL,
    denominator     DECIMAL(14, 2)  NOT NULL,
    computed_at     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (kpi_id)
) ENGINE=InnoDB;

CREATE INDEX idx_kpi6_computed_at ON kpi_claims_leakage (computed_at);


CREATE TABLE IF NOT EXISTS kpi_joint_replacement_volume (
    kpi_id          INT             NOT NULL AUTO_INCREMENT,
    kpi_value       DECIMAL(10, 4)  NOT NULL,
    numerator       INT             NOT NULL,
    denominator     INT             NOT NULL DEFAULT 1,
    computed_at     TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (kpi_id)
) ENGINE=InnoDB;

CREATE INDEX idx_kpi7_computed_at ON kpi_joint_replacement_volume (computed_at);


CREATE TABLE IF NOT EXISTS dashboard_kpi_summary (
    kpi_id              INT             NOT NULL,
    kpi_name            VARCHAR(120)    NOT NULL,
    kpi_value           DECIMAL(10, 4)  NOT NULL,
    benchmark_low       DECIMAL(10, 4)  NOT NULL,
    benchmark_high      DECIMAL(10, 4)  NOT NULL,
    direction           VARCHAR(20)     NOT NULL,
    threshold_status    VARCHAR(10)     NOT NULL,
    last_updated        TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (kpi_id)
) ENGINE=InnoDB;


CREATE OR REPLACE VIEW v_kpi_summary AS
SELECT
    kpi_id,
    kpi_name,
    kpi_value,
    benchmark_low,
    benchmark_high,
    direction,
    threshold_status,
    last_updated
FROM dashboard_kpi_summary
ORDER BY kpi_id;


DROP PROCEDURE IF EXISTS refresh_all_kpis;

DELIMITER $$

CREATE PROCEDURE refresh_all_kpis()
BEGIN
    DECLARE v_kpi1_num INT DEFAULT 0;
    DECLARE v_kpi1_den INT DEFAULT 0;
    DECLARE v_kpi1_val DECIMAL(10,4) DEFAULT 0;

    DECLARE v_kpi2_num INT DEFAULT 0;
    DECLARE v_kpi2_den INT DEFAULT 0;
    DECLARE v_kpi2_val DECIMAL(10,4) DEFAULT 0;

    DECLARE v_kpi3_num INT DEFAULT 0;
    DECLARE v_kpi3_den INT DEFAULT 0;
    DECLARE v_kpi3_val DECIMAL(10,4) DEFAULT 0;

    DECLARE v_kpi4_num INT DEFAULT 0;
    DECLARE v_kpi4_den INT DEFAULT 0;
    DECLARE v_kpi4_val DECIMAL(10,4) DEFAULT 0;

    DECLARE v_kpi5_num INT DEFAULT 0;
    DECLARE v_kpi5_den INT DEFAULT 0;
    DECLARE v_kpi5_val DECIMAL(10,4) DEFAULT 0;

    DECLARE v_kpi6_num DECIMAL(14,2) DEFAULT 0;
    DECLARE v_kpi6_den DECIMAL(14,2) DEFAULT 0;
    DECLARE v_kpi6_val DECIMAL(10,4) DEFAULT 0;

    DECLARE v_kpi7_num INT DEFAULT 0;
    DECLARE v_kpi7_val DECIMAL(10,4) DEFAULT 0;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        SET SQL_SAFE_UPDATES = 1;
        ROLLBACK;
        RESIGNAL;
    END;

    SET SQL_SAFE_UPDATES = 0;
    START TRANSACTION;

    SELECT COUNT(DISTINCT subject_id)
    INTO   v_kpi1_num
    FROM (
        SELECT a1.subject_id
        FROM   hu_mimiciii_db.admissions a1
        JOIN   hu_mimiciii_db.admissions a2
               ON  a1.subject_id  = a2.subject_id
               AND a2.admittime   > a1.dischtime
               AND a2.admittime  <= a1.dischtime + INTERVAL 7 DAY
        JOIN   hu_mimiciii_db.patients p
               ON  a1.subject_id  = p.subject_id
        WHERE  p.gender = 'F'
          AND  TIMESTAMPDIFF(YEAR, p.dob, a1.admittime) >= 18
          AND  a1.hospital_expire_flag = 0
    ) AS readm;

    SELECT COUNT(DISTINCT a.subject_id)
    INTO   v_kpi1_den
    FROM   hu_mimiciii_db.admissions a
    JOIN   hu_mimiciii_db.patients   p ON a.subject_id = p.subject_id
    WHERE  p.gender = 'F'
      AND  TIMESTAMPDIFF(YEAR, p.dob, a.admittime) >= 18
      AND  a.hospital_expire_flag = 0;

    SET v_kpi1_val = IF(v_kpi1_den = 0, 0, (v_kpi1_num * 100.0) / v_kpi1_den);

    DELETE FROM kpi_female_readmission_7day;
    INSERT INTO kpi_female_readmission_7day (kpi_value, numerator, denominator)
    VALUES (v_kpi1_val, v_kpi1_num, v_kpi1_den);

    SELECT COUNT(DISTINCT i1.subject_id)
    INTO   v_kpi2_num
    FROM   hu_mimiciii_db.icustays   i1
    JOIN   hu_mimiciii_db.icustays   i2
           ON  i1.subject_id = i2.subject_id
           AND i2.intime     > i1.outtime
           AND i2.intime    <= i1.outtime + INTERVAL 48 HOUR
    JOIN   hu_mimiciii_db.admissions a
           ON  a.hadm_id = i1.hadm_id
    WHERE  a.hospital_expire_flag = 0;

    SELECT COUNT(DISTINCT i.subject_id)
    INTO   v_kpi2_den
    FROM   hu_mimiciii_db.icustays   i
    JOIN   hu_mimiciii_db.admissions a ON a.hadm_id = i.hadm_id
    WHERE  a.hospital_expire_flag = 0;

    SET v_kpi2_val = IF(v_kpi2_den = 0, 0, (v_kpi2_num * 100.0) / v_kpi2_den);

    DELETE FROM kpi_icu_readmission_48hr;
    INSERT INTO kpi_icu_readmission_48hr (kpi_value, numerator, denominator)
    VALUES (v_kpi2_val, v_kpi2_num, v_kpi2_den);

    SELECT
        SUM(hospital_expire_flag),
        COUNT(*)
    INTO v_kpi3_num, v_kpi3_den
    FROM hu_mimiciii_db.admissions
    WHERE admission_type = 'NEWBORN';

    SET v_kpi3_val = IF(v_kpi3_den = 0, 0, (v_kpi3_num * 100.0) / v_kpi3_den);

    DELETE FROM kpi_neonatal_mortality;
    INSERT INTO kpi_neonatal_mortality (kpi_value, numerator, denominator)
    VALUES (v_kpi3_val, v_kpi3_num, v_kpi3_den);

    SELECT
        SUM(CASE WHEN a.hospital_expire_flag = 1 THEN 1 ELSE 0 END),
        COUNT(*)
    INTO v_kpi4_num, v_kpi4_den
    FROM hu_mimiciii_db.admissions a
    JOIN hu_mimiciii_db.patients   p ON a.subject_id = p.subject_id
    JOIN (
        SELECT hadm_id
        FROM   hu_mimiciii_db.diagnoses_icd
        GROUP BY hadm_id
        HAVING COUNT(DISTINCT icd9_code) >= 2
    ) d ON d.hadm_id = a.hadm_id
    WHERE TIMESTAMPDIFF(YEAR, p.dob, a.admittime) >= 60;

    SET v_kpi4_val = IF(v_kpi4_den = 0, 0, (v_kpi4_num * 100.0) / v_kpi4_den);

    DELETE FROM kpi_elderly_comorbid_mortality;
    INSERT INTO kpi_elderly_comorbid_mortality (kpi_value, numerator, denominator)
    VALUES (v_kpi4_val, v_kpi4_num, v_kpi4_den);

    SELECT SUM(is_denied), COUNT(*)
    INTO   v_kpi5_num, v_kpi5_den
    FROM   claims;

    SET v_kpi5_val = IF(v_kpi5_den = 0, 0, (v_kpi5_num * 100.0) / v_kpi5_den);

    DELETE FROM kpi_claims_denial;
    INSERT INTO kpi_claims_denial (kpi_value, numerator, denominator)
    VALUES (v_kpi5_val, v_kpi5_num, v_kpi5_den);

    SELECT
        SUM(billed_amount - paid_amount),
        SUM(billed_amount)
    INTO   v_kpi6_num, v_kpi6_den
    FROM   claims;

    SET v_kpi6_val = IF(v_kpi6_den = 0, 0, (v_kpi6_num * 100.0) / v_kpi6_den);

    DELETE FROM kpi_claims_leakage;
    INSERT INTO kpi_claims_leakage (kpi_value, numerator, denominator)
    VALUES (v_kpi6_val, v_kpi6_num, v_kpi6_den);

    SELECT COUNT(DISTINCT hadm_id)
    INTO   v_kpi7_num
    FROM   hu_mimiciii_db.procedures_icd
    WHERE  icd9_code IN ('8151','8152','8153','8154','8155');

    SET v_kpi7_val = v_kpi7_num;

    DELETE FROM kpi_joint_replacement_volume;
    INSERT INTO kpi_joint_replacement_volume (kpi_value, numerator)
    VALUES (v_kpi7_val, v_kpi7_num);

    DELETE FROM dashboard_kpi_summary;

    INSERT INTO dashboard_kpi_summary
        (kpi_id, kpi_name, kpi_value, benchmark_low, benchmark_high, direction, threshold_status)
    VALUES
    (
        1, 'Female 7-Day Readmission Rate',
        ROUND(v_kpi1_val, 4), 15.00, 20.00, 'lower_better',
        CASE
            WHEN v_kpi1_val < 15  THEN 'GREEN'
            WHEN v_kpi1_val <= 20 THEN 'YELLOW'
            ELSE 'RED'
        END
    ),
    (
        2, 'ICU 48-Hour Readmission Rate',
        ROUND(v_kpi2_val, 4), 5.00, 8.00, 'lower_better',
        CASE
            WHEN v_kpi2_val < 5  THEN 'GREEN'
            WHEN v_kpi2_val <= 8 THEN 'YELLOW'
            ELSE 'RED'
        END
    ),
    (
        3, 'Neonatal Mortality Rate',
        ROUND(v_kpi3_val, 4), 0.50, 1.00, 'lower_better',
        CASE
            WHEN v_kpi3_val <= 0.5 THEN 'GREEN'
            WHEN v_kpi3_val <= 1.0 THEN 'YELLOW'
            ELSE 'RED'
        END
    ),
    (
        4, 'Mortality Rate - Age >=60 with Comorbidities',
        ROUND(v_kpi4_val, 4), 10.00, 15.00, 'lower_better',
        CASE
            WHEN v_kpi4_val <= 10 THEN 'GREEN'
            WHEN v_kpi4_val <= 15 THEN 'YELLOW'
            ELSE 'RED'
        END
    ),
    (
        5, 'Claims Denial Rate (CONCEPTUAL)',
        ROUND(v_kpi5_val, 4), 5.00, 10.00, 'lower_better',
        CASE
            WHEN v_kpi5_val < 5  THEN 'GREEN'
            WHEN v_kpi5_val <= 10 THEN 'YELLOW'
            ELSE 'RED'
        END
    ),
    (
        6, 'Claims Leakage Rate (CONCEPTUAL)',
        ROUND(v_kpi6_val, 4), 2.00, 5.00, 'lower_better',
        CASE
            WHEN v_kpi6_val < 2  THEN 'GREEN'
            WHEN v_kpi6_val <= 5 THEN 'YELLOW'
            ELSE 'RED'
        END
    ),
    (
        7, 'Knee/Hip Replacement Volume',
        ROUND(v_kpi7_val, 4), 25.00, 50.00, 'higher_better',
        CASE
            WHEN v_kpi7_val >= 50 THEN 'GREEN'
            WHEN v_kpi7_val >= 25 THEN 'YELLOW'
            ELSE 'RED'
        END
    );

    COMMIT;
    SET SQL_SAFE_UPDATES = 1;

    SELECT 'refresh_all_kpis completed successfully' AS status, NOW() AS completed_at;
END$$

DELIMITER ;
