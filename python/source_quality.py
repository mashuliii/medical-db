"""Source validation without PostgreSQL. Run before the batch import."""
import argparse
import json
from collections import Counter
from pathlib import Path
from source_data import ROOT, RESULTS, TABLES, INTEGER_FIELDS, FLOAT_FIELDS, rows, digest

def run(folder):
    report = {}
    parents = {}
    for source, cols in TABLES.items():
        path = Path(folder) / (source + ".csv.gz")
        keys = set()
        missing = Counter()
        duplicates = orphans = invalid = n = 0
        for row in rows(path, source):
            n += 1
            key = row[0]
            if key in keys:
                duplicates += 1
            keys.add(key)
            for column, value in zip(cols, row):
                if value is None:
                    missing[column] += 1
                elif column in INTEGER_FIELDS or column in FLOAT_FIELDS:
                    try:
                        int(value) if column in INTEGER_FIELDS else float(value)
                    except ValueError:
                        invalid += 1
            if source != "hospital":
                parent, fk = ("hospital", "hospitalid") if source == "patient" else ("patient", "patientunitstayid")
                if row[cols.index(fk)] not in parents[parent]:
                    orphans += 1
        if source in ("hospital", "patient"):
            parents[source] = keys
        report[source] = {
            "rows": n, "duplicate_keys": duplicates, "orphan_rows": orphans,
            "invalid_numeric_values": invalid, "missing": {c: missing[c] for c in cols},
            "sha256": digest(path)
        }
        print(f"{source}: {n:,} строк, дубликаты={duplicates}, потерянные связи={orphans}, ошибки типов={invalid}", flush=True)
        if duplicates or orphans or invalid or missing[cols[0]] or (source == "patient" and missing["uniquepid"]):
            raise ValueError(f"Проверка целостности не пройдена: {source}")
    result = {"total_rows": sum(x["rows"] for x in report.values()), "tables": report}
    if result["total_rows"] < 1000000:
        raise ValueError("Недостаточно строк для проекта")
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "source_quality.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Всего: {result['total_rows']:,} строк.", flush=True)
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--folder", type=Path, default=ROOT / "data")
    run(p.parse_args().folder)
