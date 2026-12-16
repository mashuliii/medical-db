# Результаты проверок администратора БД

## Функции и триггеры
- `assess_stay_risk()` вернул `LOW` для минимального `patientunitstayid`.
- Триггер `trg_patient_audit` создан. После тестового INSERT в `audit_log` появилась запись `operation=INSERT`, `new_data->>'uniquepid' = TEST_PID`.

## Роли и права
| Роль | Разрешено | Запрещено |
|---|---|---|
| med_analyst | SELECT hospital_summary (258) | SELECT patient → permission denied |
| med_clinician | SELECT patient без uniquepid (141764 / 87 / Female) | SELECT uniquepid → permission denied for column |
| med_auditor | SELECT audit_log (0) | INSERT audit_log → permission denied |

## Статистика
- patient: 2520 строк
- Всего строк по всем таблицам: 2 485 286
- Скриншоты статистики: `06_statistics.png`

## Скриншоты
- `01_function_risk.png`
- `02_audit_trigger.png`
- `03_role_analyst.png`
- `04_role_clinician.png`
- `05_role_auditor.png`
- `06_statistics.png`