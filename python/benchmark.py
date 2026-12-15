"""Reproducible EXPLAIN ANALYZE comparison on the disposable project DB."""
import csv
import json
import statistics
from db_access import connect
from source_data import ROOT, RESULTS

# Same query patterns as sql/queries.sql (2,4,5,6,7), with the same real stay
# in all five event tables. No forced scan types.
QUERIES = [
    ("2", "Анализы и оконная функция", "ix_lab", "lab (patientunitstayid, labresultoffset)",
     """SELECT patientunitstayid, labname, labresult, avg(labresult) OVER (PARTITION BY labname) AS mean_result
        FROM medical.lab WHERE patientunitstayid=%s"""),
    ("4", "Назначения", "ix_medication", "medication (patientunitstayid)",
     "SELECT * FROM medical.medication WHERE patientunitstayid=%s"),
    ("5", "Динамика показателей", "ix_vitalperiodic", "vitalperiodic (patientunitstayid, observationoffset)",
     "SELECT * FROM medical.vitalperiodic WHERE patientunitstayid=%s ORDER BY observationoffset"),
    ("6", "Лечебные мероприятия", "ix_treatment", "treatment (patientunitstayid)",
     "SELECT * FROM medical.treatment WHERE patientunitstayid=%s"),
    ("7", "Диагнозы", "ix_diagnosis", "diagnosis (patientunitstayid)",
     "SELECT * FROM medical.diagnosis WHERE patientunitstayid=%s"),
]
SOURCES = ("lab", "medication", "vitalperiodic", "treatment", "diagnosis")

def nodes(plan):
    return [plan] + [n for child in plan.get("Plans", []) for n in nodes(child)]

def scan_types(plan):
    return ", ".join(dict.fromkeys(n["Node Type"] for n in nodes(plan) if "Scan" in n["Node Type"])) or "—"

def indexes_used(plan):
    return ", ".join(dict.fromkeys(n["Index Name"] for n in nodes(plan) if "Index Name" in n)) or "—"

def run_phase(stay, phase):
    all_plans = {}
    for qid, label, index, desc, query in QUERIES:
        print(f"EXPLAIN {phase}: {qid}. {label}", flush=True)
        with connect() as conn:
            conn.autocommit = True
            conn.prepare_threshold = None
            # Clear session state and prepared plans, NOT PostgreSQL shared buffers or OS cache.
            conn.execute("DISCARD ALL")
            plans = [conn.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + query,
                                  (stay,), prepare=False).fetchone()[0][0]
                     for _ in range(4)]
        all_plans[qid] = {"label": label, "sql": query, "stay_id": stay, "runs": plans}
    return all_plans

def summary(phase, qid):
    runs = phase[qid]["runs"]
    warm = runs[1:]
    # Use the run with median execution time to report its corresponding plan and buffers.
    m = sorted(warm, key=lambda x: x["Execution Time"])[1]
    plan = m["Plan"]
    return {
        "first_execution_ms": runs[0]["Execution Time"],
        "execution_ms": statistics.median(x["Execution Time"] for x in warm),
        "planning_ms": m["Planning Time"],
        "scan": scan_types(plan), "used_indexes": indexes_used(plan),
        "hit": plan.get("Shared Hit Blocks", 0), "read": plan.get("Shared Read Blocks", 0),
        "actual_rows": plan.get("Actual Rows", 0)
    }

def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    with connect() as conn:
        database, version = conn.execute("SELECT current_database(), version()").fetchone()
        if not (database == "medical_db" or database.startswith("medical_db_")):
            raise RuntimeError("Запускай сравнение только на учебной medical_db.")
        for _, _, index, _, _ in QUERIES:
            # Names are constants declared above; never accept arbitrary input.
            conn.execute("DROP INDEX IF EXISTS medical." + index)
        for t in SOURCES:
            conn.execute("ANALYZE medical." + t)
        # min(patientunitstayid) from patient has no lab/diagnosis/treatment rows.
        # Choose the smallest stay that occurs in all five tables instead.
        intersection = " INTERSECT ".join("SELECT patientunitstayid FROM medical." + t for t in SOURCES)
        stay = conn.execute("SELECT min(patientunitstayid) FROM (" + intersection + ") AS common").fetchone()[0]
        if stay is None:
            raise RuntimeError("Нет общего пребывания для пяти запросов.")
    before = run_phase(stay, "до")
    with connect() as conn:
        conn.execute((ROOT / "sql" / "indexes.sql").read_text(encoding="utf-8"))
        for t in SOURCES:
            conn.execute("ANALYZE medical." + t)
    after = run_phase(stay, "после")
    with connect() as conn:
        sizes = conn.execute("""SELECT indexrelname, pg_relation_size(indexrelid)
             FROM pg_stat_user_indexes WHERE schemaname='medical' ORDER BY indexrelname""").fetchall()
    stats = []
    for qid, label, index, desc, _ in QUERIES:
        b, a = summary(before, qid), summary(after, qid)
        if b["actual_rows"] != a["actual_rows"] or not b["actual_rows"]:
            raise AssertionError(f"Запрос {qid}: результат изменился или пуст")
        ratio = b["execution_ms"] / a["execution_ms"] if a["execution_ms"] else None
        stats.append({"query": qid, "label": label, "planned_index": index,
                      "index_definition": desc, "before": b, "after": a,
                      "speedup": ratio, "index_bytes": dict(sizes).get(index, 0)})
    for phase, plans in [("before", before), ("after", after)]:
        (RESULTS / f"explain_{phase}.json").write_text(
            json.dumps({"server": version, "database": database, "stay_id": stay, "queries": plans},
                       ensure_ascii=False, indent=2), encoding="utf-8")
    (RESULTS / "benchmark.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    with (RESULTS / "benchmark.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["query", "index", "before_ms", "after_ms", "scan_before", "scan_after",
                         "hit_before", "read_before", "hit_after", "read_after", "speedup"])
        for s in stats:
            b, a = s["before"], s["after"]
            writer.writerow([s["query"], s["planned_index"], b["execution_ms"], a["execution_ms"],
                             b["scan"], a["scan"], b["hit"], b["read"], a["hit"], a["read"], s["speedup"]])
    lines = [
        "## Реальные результаты EXPLAIN ANALYZE",
        f"Сервер: {version}. База: `{database}`. Идентификатор пребывания: `{stay}`.",
        "Номера соответствуют запросам 2, 4, 5, 6, 7 из sql/queries.sql. Для измерения выбран один общий непустой идентификатор, вместо минимального ID из patient.",
        "",
        "| Запрос | Индекс (B-tree) | Время до, мс | Время после, мс | Сканирование до / после | Hit/read до | Hit/read после | До/после |",
        "|---|---|---:|---:|---|---:|---:|---:|",
    ]
    for s in stats:
        b, a = s["before"], s["after"]
        speed = f"{s['speedup']:.2f}×" if s["speedup"] is not None else "н/д"
        lines.append(f"| {s['query']}. {s['label']} | {s['planned_index']} | {b['execution_ms']:.3f} | {a['execution_ms']:.3f} | {b['scan']} / {a['scan']} | {b['hit']}/{b['read']} | {a['hit']}/{a['read']} | {speed} |")
    lines += ["", "### Разбор каждого запроса", ""]
    for s in stats:
        b, a = s["before"], s["after"]
        change = "ускорился" if b["execution_ms"] > a["execution_ms"] else "не ускорился"
        lines.append(f"- **{s['query']}. {s['label']}**: {s['index_definition']}; запрос {change}. "
                     f"Строк в результате: {a['actual_rows']}; планирование {b['planning_ms']:.3f} → {a['planning_ms']:.3f} мс; "
                     f"индексы в плане до/после: {b['used_indexes']} / {a['used_indexes']}; "
                     f"первое выполнение {b['first_execution_ms']:.3f} → {a['first_execution_ms']:.3f} мс. "
                     f"Размер созданного индекса: {s['index_bytes']:,} байт.")
    lines += ["", "### Методика кеширования", "",
              "Для каждого запроса и фазы открыто отдельное соединение; DISCARD ALL сбрасывает состояние сеанса, автоматическая подготовка отключена. PostgreSQL не кеширует готовый результат SELECT. "
              "Первый запуск сохранён отдельно, в таблице медиана трёх следующих запусков и буферы соответствующего медианного плана. "
              "Shared hit/read — попадания в shared buffers и чтения блоков в них (чтение не обязательно означает обращение к физическому диску). "
              "Общие буферы и кеш ОС не очищались (включая эффект предварительного ANALYZE и поиска ID). Полностью холодный замер требует отдельного стенда и административной очистки кеша; эти результаты — сравнение прогретого кеша.",
              "", "Полные планы: docs/results/explain_before.json и explain_after.json."]
    section = "\n".join(lines) + "\n"
    (RESULTS / "benchmark.md").write_text(section, encoding="utf-8")
    print("Сравнение пяти запросов завершено.", flush=True)
    return section

if __name__ == "__main__":
    main()
