"""Developer: PostgreSQL access, staging import, transaction, CSV export."""
import argparse
import json
import os
from pathlib import Path
import pandas as pd
import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb
from source_data import ROOT, RESULTS, TABLES, rows
# TABLES["hospital"] uses numbedscategory, exactly as sql/schema.sql and hospital.csv.gz.

_connection_options = {}

def configure(**kwargs):
    """Credentials live only in this Python process."""
    _connection_options.clear()
    _connection_options.update(kwargs)

def connect():
    if _connection_options:
        return psycopg.connect(**_connection_options)
    return psycopg.connect(os.environ.get("DATABASE_URL", ""))

def columns_sql(cols):
    return sql.SQL(", ").join(map(sql.Identifier, cols))

def load(folder):
    """Stage selected fields, then publish the whole import atomically."""
    counts = {}
    with connect() as conn, conn.cursor() as cur:
        for source, cols in TABLES.items():
            dest = sql.Identifier("medical", source.lower())
            stage = sql.Identifier("stage_" + source.lower())
            cur.execute(sql.SQL("SELECT EXISTS (SELECT 1 FROM {})").format(dest))
            if cur.fetchone()[0]:
                raise ValueError(f"Таблица {source} не пуста. Используй новую учебную БД.")
            cur.execute(sql.SQL("CREATE TEMP TABLE {} (LIKE {}) ON COMMIT DROP").format(stage, dest))
            statement = sql.SQL("COPY {} ({}) FROM STDIN").format(stage, columns_sql(cols))
            n = 0
            with cur.copy(statement) as copy:
                for row in rows(Path(folder) / (source + ".csv.gz"), source):
                    copy.write_row(row)
                    n += 1
            insert = sql.SQL("INSERT INTO {} ({}) SELECT {} FROM {}").format(
                dest, columns_sql(cols), columns_sql(cols), stage)
            cur.execute(insert)
            if cur.rowcount != n:
                raise RuntimeError(f"Не совпало число строк: {source}")
            counts[source] = n
            print(f"Загружено {source}: {n:,}", flush=True)
            cur.execute(sql.SQL("DROP TABLE {}").format(stage))
        if sum(counts.values()) < 1_000_000:
            raise ValueError("Недостаточно строк для проекта")
        cur.execute("INSERT INTO medical.import_run(source_version,row_counts) VALUES (%s,%s)",
                    ("2.0.1", Jsonb(counts)))
        cur.execute("REFRESH MATERIALIZED VIEW medical.hospital_summary")
    print(f"COMMIT: {sum(counts.values()):,} строк.", flush=True)
    return counts

def select_stay(stay):
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM medical.patient WHERE patientunitstayid=%s", (stay,)).fetchone()

def update(stay, unit):
    """UPDATE commits on success; connection context rolls back on exception."""
    try:
        with connect() as conn:
            result = conn.execute("UPDATE medical.patient SET unittype=%s WHERE patientunitstayid=%s",
                                  (unit, stay))
            if result.rowcount != 1:
                raise ValueError("Пребывание не найдено")
    except (psycopg.Error, ValueError):
        print("ROLLBACK: изменение не сохранено.")
        raise

def export():
    with connect() as conn:
        cur = conn.execute("SELECT * FROM medical.hospital_summary ORDER BY hospitalid, unittype")
        df = pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])
        RESULTS.mkdir(parents=True, exist_ok=True)
        df.to_csv(RESULTS / "hospital_summary_export.csv", index=False, encoding="utf-8")
    print(f"pandas: выгружено {len(df)} групп.", flush=True)
    return df

def quality():
    results = {}
    with connect() as conn:
        for source, cols in TABLES.items():
            table = sql.Identifier("medical", source.lower())
            key = sql.Identifier(cols[0])
            q = sql.SQL("SELECT count(*), count(*)-count(DISTINCT {}), {} FROM {}").format(
                key, sql.SQL(", ").join(sql.SQL("count(*)-count({})").format(sql.Identifier(c)) for c in cols),
                table)
            n, duplicates, *missing = conn.execute(q).fetchone()
            results[source] = {"rows": n, "duplicate_keys": duplicates,
                               "missing": dict(zip(cols, missing))}
            print(f"PostgreSQL: {source} — {n:,} строк.", flush=True)
    result = {"total_rows": sum(r["rows"] for r in results.values()), "tables": results}
    (RESULTS / "db_quality.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["load", "select", "update", "export", "quality"])
    parser.add_argument("--folder", default=ROOT / "data", type=Path)
    parser.add_argument("--stay", type=int)
    parser.add_argument("--unit")
    a = parser.parse_args()
    if a.action in ("select", "update") and a.stay is None:
        parser.error("--stay required")
    if a.action == "update" and not a.unit:
        parser.error("--unit required")
    actions = {"load": lambda: load(a.folder), "select": lambda: print(select_stay(a.stay)),
               "update": lambda: update(a.stay, a.unit), "export": export, "quality": quality}
    actions[a.action]()
