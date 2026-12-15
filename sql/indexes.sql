SET search_path TO medical;
CREATE INDEX IF NOT EXISTS ix_lab ON lab (patientunitstayid, labresultoffset);
CREATE INDEX IF NOT EXISTS ix_diagnosis ON diagnosis (patientunitstayid);
CREATE INDEX IF NOT EXISTS ix_medication ON medication (patientunitstayid);
CREATE INDEX IF NOT EXISTS ix_vitalperiodic ON vitalperiodic (patientunitstayid, observationoffset);
CREATE INDEX IF NOT EXISTS ix_treatment ON treatment (patientunitstayid);
