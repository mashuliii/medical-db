CREATE SCHEMA IF NOT EXISTS medical;
SET search_path TO medical;
CREATE TABLE hospital (hospitalid integer PRIMARY KEY, region text, numbedscategory text, teachingstatus text);
CREATE TABLE patient (patientunitstayid integer PRIMARY KEY, hospitalid integer NOT NULL REFERENCES hospital, uniquepid text NOT NULL, age text, gender text, unittype text, unitdischargeoffset integer, unitdischargestatus text);
CREATE TABLE diagnosis (diagnosisid bigint PRIMARY KEY, patientunitstayid integer NOT NULL REFERENCES patient, diagnosisoffset integer, diagnosisstring text, icd9code text);
CREATE TABLE lab (labid bigint PRIMARY KEY, patientunitstayid integer NOT NULL REFERENCES patient, labresultoffset integer, labname text, labresult double precision);
CREATE TABLE medication (medicationid bigint PRIMARY KEY, patientunitstayid integer NOT NULL REFERENCES patient, drugname text, drugstartoffset integer, drugstopoffset integer);
CREATE TABLE treatment (treatmentid bigint PRIMARY KEY, patientunitstayid integer NOT NULL REFERENCES patient, treatmentoffset integer, treatmentstring text);
CREATE TABLE vitalperiodic (vitalperiodicid bigint PRIMARY KEY, patientunitstayid integer NOT NULL REFERENCES patient, observationoffset integer, heartrate integer, sao2 integer, respiration integer);
CREATE TABLE vitalaperiodic (vitalaperiodicid bigint PRIMARY KEY, patientunitstayid integer NOT NULL REFERENCES patient, observationoffset integer, noninvasivesystolic real, noninvasivediastolic real);
CREATE TABLE audit_log (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, actor text NOT NULL, happened_at timestamptz NOT NULL DEFAULT now(), table_name text NOT NULL, operation text NOT NULL CHECK (operation IN ('INSERT','UPDATE','DELETE')), old_data jsonb, new_data jsonb);
CREATE TABLE import_run (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, source_version text NOT NULL, loaded_at timestamptz NOT NULL DEFAULT now(), row_counts jsonb NOT NULL, UNIQUE(source_version, loaded_at));
CREATE VIEW stay_summary AS SELECT p.patientunitstayid, p.hospitalid, p.unittype, p.unitdischargeoffset, p.unitdischargestatus FROM patient p;
CREATE MATERIALIZED VIEW hospital_summary AS SELECT hospitalid, unittype, count(*) AS stays, avg(unitdischargeoffset)/60.0 AS avg_hours, count(*) FILTER (WHERE unitdischargestatus='Expired') AS deaths FROM patient GROUP BY hospitalid, unittype WITH NO DATA;

-- Индекс для связи больницы и пребываний; остальные индексы создаются в indexes.sql.
CREATE INDEX ix_patient_hospital ON patient (hospitalid);
