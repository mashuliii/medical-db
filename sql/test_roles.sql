-- Файл: sql/test_roles.sql
-- Проверка разрешённых и запрещённых операций для ролей

-- Блок 1: аналитик
SET ROLE med_analyst;
SELECT count(*) FROM medical.hospital_summary;
SELECT count(*) FROM medical.patient;
RESET ROLE;

-- Блок 2: врач
SET ROLE med_clinician;
SELECT patientunitstayid, age, gender FROM medical.patient LIMIT 1;
SELECT uniquepid FROM medical.patient LIMIT 1;
RESET ROLE;

-- Блок 3: аудитор
SET ROLE med_auditor;
SELECT count(*) FROM medical.audit_log;
INSERT INTO medical.audit_log(actor, table_name, operation) VALUES ('test','test','INSERT');
RESET ROLE;