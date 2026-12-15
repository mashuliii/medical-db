"""Integration checks, run only in a fresh educational database."""
import json
import pandas as pd
import psycopg
from db_access import connect, select_stay, update
from source_data import RESULTS, TABLES

def audit_count(conn, stay):
    return conn.execute("""SELECT count(*) FROM medical.audit_log
        WHERE table_name='patient' AND (new_data->>'patientunitstayid')::integer=%s""",
        (stay,)).fetchone()[0]

def main():
    with connect() as conn:
        stay, unit, duration = conn.execute("""SELECT patientunitstayid, unittype, unitdischargeoffset
            FROM medical.patient ORDER BY patientunitstayid LIMIT 1""").fetchone()
        before = audit_count(conn, stay)
    assert select_stay(stay)[0] == stay
    marker = "DEVELOPER_TEST"
    if marker == unit:
        marker += "_2"
    # Prove a real committed change is visible from a separate connection.
    try:
        update(stay, marker)
        with connect() as conn:
            assert conn.execute("SELECT unittype FROM medical.patient WHERE patientunitstayid=%s",
                                (stay,)).fetchone()[0] == marker
    finally:
        update(stay, unit)
    with connect() as conn:
        assert audit_count(conn, stay) == before + 2
        before_rollback = audit_count(conn, stay)
    try:
        with connect() as conn:
            conn.execute("UPDATE medical.patient SET unittype=%s WHERE patientunitstayid=%s", (marker, stay))
            # The administrator's BEFORE trigger rejects the invalid duration.
            conn.execute("UPDATE medical.patient SET unitdischargeoffset=-1 WHERE patientunitstayid=%s", (stay,))
    except psycopg.Error as exc:
        if exc.sqlstate != "P0001":
            raise
        rollback_error = exc.sqlstate
    else:
        raise AssertionError("Триггер не отклонил отрицательную длительность.")
    with connect() as conn:
        assert conn.execute("SELECT unittype,unitdischargeoffset FROM medical.patient WHERE patientunitstayid=%s",
                            (stay,)).fetchone() == (unit, duration)
        assert audit_count(conn, stay) == before_rollback
        conn.execute("REFRESH MATERIALIZED VIEW medical.hospital_summary")
        version, row_counts = conn.execute("SELECT source_version,row_counts FROM medical.import_run ORDER BY id DESC LIMIT 1").fetchone()
    source = json.loads((RESULTS / "source_quality.json").read_text(encoding="utf-8"))
    db = json.loads((RESULTS / "db_quality.json").read_text(encoding="utf-8"))
    assert version == "2.0.1"
    for name in TABLES:
        s, d = source["tables"][name], db["tables"][name]
        for field in ("rows", "duplicate_keys", "missing"):
            assert s[field] == d[field], f"{name}: {field}"
        assert row_counts[name] == s["rows"]
    result = {"parameterized_select": "PASS", "commit": "PASS", "restore_original": "PASS",
              "rollback": "PASS", "rollback_sqlstate": rollback_error, "audit": "PASS",
              "source_vs_db": "PASS", "import_version": version, "row_count": db["total_rows"]}
    (RESULTS / "db_tests.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("Тесты SELECT, COMMIT, ROLLBACK, аудита и сверки строк: PASS", flush=True)
    return result

if __name__ == "__main__":
    main()
