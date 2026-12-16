-- Файл: sql/triggers_functions.sql
-- Роль: администратор БД
-- Назначение: функция оценки риска пребывания и триггер аудита изменений patient

SET search_path TO medical;

-- 1. Функция оценки риска пребывания пациента
CREATE OR REPLACE FUNCTION medical.assess_stay_risk(p_stay_id integer)
RETURNS text
LANGUAGE plpgsql
AS $$
DECLARE
    v_hours numeric;
    v_status text;
    v_risk text;
BEGIN
    SELECT unitdischargeoffset / 60.0, unitdischargestatus
    INTO v_hours, v_status
    FROM medical.patient
    WHERE patientunitstayid = p_stay_id;

    IF NOT FOUND THEN
        RETURN 'UNKNOWN';
    END IF;

    IF v_status = 'Expired' OR v_hours > 14 * 24 THEN
        v_risk := 'HIGH';
    ELSIF v_hours > 7 * 24 THEN
        v_risk := 'MEDIUM';
    ELSE
        v_risk := 'LOW';
    END IF;

    RETURN v_risk;
END;
$$;

-- 2. Функция аудита: записывает изменения в medical.audit_log в формате JSONB
CREATE OR REPLACE FUNCTION medical.audit_row_change()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO medical.audit_log(actor, table_name, operation, old_data, new_data)
    VALUES (
        current_user,
        TG_TABLE_NAME,
        TG_OP,
        CASE WHEN TG_OP IN ('UPDATE','DELETE') THEN to_jsonb(OLD) END,
        CASE WHEN TG_OP IN ('INSERT','UPDATE') THEN to_jsonb(NEW) END
    );
    RETURN COALESCE(NEW, OLD);
END;
$$;

-- 3. Триггер аудита на medical.patient
DROP TRIGGER IF EXISTS trg_patient_audit ON medical.patient;
CREATE TRIGGER trg_patient_audit
AFTER INSERT OR UPDATE OR DELETE ON medical.patient
FOR EACH ROW
EXECUTE FUNCTION medical.audit_row_change();