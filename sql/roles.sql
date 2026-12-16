-- Файл: sql/roles.sql
-- Роль: администратор БД
-- Назначение: создание ролей и назначение прав доступа

-- Роль 1: администратор БД
CREATE ROLE med_admin WITH LOGIN PASSWORD 'AdminPass123!';
GRANT ALL PRIVILEGES ON SCHEMA medical TO med_admin;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA medical TO med_admin;

-- Роль 2: аналитик (только чтение витрины, без персональных данных)
CREATE ROLE med_analyst WITH LOGIN PASSWORD 'AnalystPass123!';
GRANT USAGE ON SCHEMA medical TO med_analyst;
GRANT SELECT ON medical.hospital_summary TO med_analyst;
GRANT SELECT ON medical.stay_summary TO med_analyst;

-- Роль 3: врач (patient без uniquepid — обезличивание ПДн)
CREATE ROLE med_clinician WITH LOGIN PASSWORD 'ClinicianPass123!';
GRANT USAGE ON SCHEMA medical TO med_clinician;
GRANT SELECT (patientunitstayid, hospitalid, age, gender, unittype,
              unitdischargeoffset, unitdischargestatus)
    ON medical.patient TO med_clinician;
GRANT SELECT ON medical.diagnosis, medical.lab, medical.medication,
                medical.treatment, medical.vitalperiodic, medical.vitalaperiodic
    TO med_clinician;

-- Роль 4: аудитор (только чтение журнала аудита)
CREATE ROLE med_auditor WITH LOGIN PASSWORD 'AuditorPass123!';
GRANT USAGE ON SCHEMA medical TO med_auditor;
GRANT SELECT ON medical.audit_log TO med_auditor;