-- Файл: sql/statistics.sql
-- Статистика базы данных

SELECT relname AS table_name,
       pg_size_pretty(pg_total_relation_size(relid)) AS total_size
FROM pg_catalog.pg_statio_user_tables
WHERE schemaname = 'medical'
ORDER BY pg_total_relation_size(relid) DESC;

SELECT 'patient' AS tbl, count(*) FROM medical.patient
UNION ALL SELECT 'lab', count(*) FROM medical.lab
UNION ALL SELECT 'diagnosis', count(*) FROM medical.diagnosis
UNION ALL SELECT 'medication', count(*) FROM medical.medication
UNION ALL SELECT 'audit_log', count(*) FROM medical.audit_log;

SELECT relname, seq_scan, idx_scan, n_tup_ins, n_tup_upd, n_tup_del
FROM pg_stat_user_tables
WHERE schemaname = 'medical'
ORDER BY seq_scan DESC;

SELECT pg_size_pretty(pg_total_relation_size('medical.audit_log')) AS audit_size;

SELECT actor, table_name, operation, happened_at
FROM medical.audit_log
ORDER BY happened_at DESC
LIMIT 5;