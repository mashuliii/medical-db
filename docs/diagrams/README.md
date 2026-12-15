# ER-диаграмма

```mermaid
erDiagram
    hospital ||--o{ patient : hospitalid
    patient ||--o{ diagnosis : patientunitstayid
    patient ||--o{ lab : patientunitstayid
    patient ||--o{ medication : patientunitstayid
    patient ||--o{ treatment : patientunitstayid
    patient ||--o{ vitalperiodic : patientunitstayid
    patient ||--o{ vitalaperiodic : patientunitstayid
```

Служебные таблицы audit_log и import_run не имеют внешних ключей к клиническим таблицам. Исходник: [er_diagram.dot](er_diagram.dot).
