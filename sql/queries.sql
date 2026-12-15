-- Запуск от владельца учебной БД после загрузки данных.
-- Пользователь med_analyst имеет право только на чтение готовой витрины.
SET search_path TO medical;
REFRESH MATERIALIZED VIEW hospital_summary;
-- 1. Топ-5 больниц по средней длительности пребывания
WITH durations AS (SELECT hospitalid, avg(unitdischargeoffset)/60.0 AS hours FROM patient GROUP BY hospitalid) SELECT h.hospitalid, d.hours FROM durations d JOIN hospital h USING(hospitalid) ORDER BY hours DESC NULLS LAST LIMIT 5;

-- 2. Сравнение результатов анализов внутри пребывания по названию анализа
SELECT patientunitstayid, labname, labresult, avg(labresult) OVER (PARTITION BY labname) AS mean_result FROM lab WHERE patientunitstayid = (SELECT min(patientunitstayid) FROM patient);

-- 3. Количество диагнозов по типу отделения
SELECT p.unittype, count(d.diagnosisid) FROM patient p JOIN diagnosis d USING(patientunitstayid) GROUP BY p.unittype;

-- 4. Назначения выбранного пребывания
SELECT * FROM medication WHERE patientunitstayid = (SELECT min(patientunitstayid) FROM patient);

-- 5. Динамика жизненных показателей
SELECT * FROM vitalperiodic WHERE patientunitstayid = (SELECT min(patientunitstayid) FROM patient) ORDER BY observationoffset;

-- 6. Лечебные мероприятия
SELECT * FROM treatment WHERE patientunitstayid = (SELECT min(patientunitstayid) FROM patient);

-- 7. Диагнозы выбранного пребывания
SELECT * FROM diagnosis WHERE patientunitstayid = (SELECT min(patientunitstayid) FROM patient);

-- 8. Агрегированная витрина
SELECT * FROM hospital_summary ORDER BY stays DESC;
