-- Контроль числа строк и витрины после загрузки.
SELECT table_name, n AS row_count FROM (
    SELECT 'hospital' AS table_name, count(*) AS n FROM medical.hospital
    UNION ALL SELECT 'patient', count(*) FROM medical.patient
    UNION ALL SELECT 'diagnosis', count(*) FROM medical.diagnosis
    UNION ALL SELECT 'lab', count(*) FROM medical.lab
    UNION ALL SELECT 'medication', count(*) FROM medical.medication
    UNION ALL SELECT 'treatment', count(*) FROM medical.treatment
    UNION ALL SELECT 'vitalperiodic', count(*) FROM medical.vitalperiodic
    UNION ALL SELECT 'vitalaperiodic', count(*) FROM medical.vitalaperiodic
) AS counts
UNION ALL
SELECT 'TOTAL', (SELECT count(*) FROM medical.hospital) + (SELECT count(*) FROM medical.patient) + (SELECT count(*) FROM medical.diagnosis) + (SELECT count(*) FROM medical.lab) + (SELECT count(*) FROM medical.medication) + (SELECT count(*) FROM medical.treatment) + (SELECT count(*) FROM medical.vitalperiodic) + (SELECT count(*) FROM medical.vitalaperiodic);

REFRESH MATERIALIZED VIEW medical.hospital_summary;
SELECT (SELECT count(*) FROM medical.patient) AS source_stays,
       (SELECT coalesce(sum(stays),0) FROM medical.hospital_summary) AS mart_stays,
       (SELECT count(*) FROM medical.hospital_summary) AS mart_rows;
