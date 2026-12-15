"""Common mapping between PhysioNet CSV fields and medical schema."""
import csv
import gzip
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs" / "results"
TABLES = {
    "hospital": ["hospitalid", "region", "numbedscategory", "teachingstatus"],
    "patient": ["patientunitstayid", "hospitalid", "uniquepid", "age", "gender", "unittype", "unitdischargeoffset", "unitdischargestatus"],
    "diagnosis": ["diagnosisid", "patientunitstayid", "diagnosisoffset", "diagnosisstring", "icd9code"],
    "lab": ["labid", "patientunitstayid", "labresultoffset", "labname", "labresult"],
    "medication": ["medicationid", "patientunitstayid", "drugname", "drugstartoffset", "drugstopoffset"],
    "treatment": ["treatmentid", "patientunitstayid", "treatmentoffset", "treatmentstring"],
    "vitalPeriodic": ["vitalperiodicid", "patientunitstayid", "observationoffset", "heartrate", "sao2", "respiration"],
    "vitalAperiodic": ["vitalaperiodicid", "patientunitstayid", "observationoffset", "noninvasivesystolic", "noninvasivediastolic"],
}
INTEGER_FIELDS = {c for c in {x for cols in TABLES.values() for x in cols}
                  if c.endswith("id") or c.endswith("offset")} - {"uniquepid"}
INTEGER_FIELDS.update(["heartrate", "sao2", "respiration"])
FLOAT_FIELDS = {"labresult", "noninvasivesystolic", "noninvasivediastolic"}

def digest(path):
    with open(path, "rb") as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def rows(path, source):
    """Read only the selected source columns; blank values become None."""
    cols = TABLES[source]
    with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        lookup = {name.lower(): name for name in reader.fieldnames or []}
        missing = [c for c in cols if c not in lookup]
        if missing:
            raise ValueError(f"{path.name}: отсутствуют столбцы {missing}")
        for row in reader:
            values = [row[lookup[c]] for c in cols]
            yield tuple(v if v not in ("", None) else None for v in values)
