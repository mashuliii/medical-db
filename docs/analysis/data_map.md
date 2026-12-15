# Предметная область и карта данных

Система хранит сведения о пребывании пациентов в отделениях интенсивной терапии. Она объединяет данные больниц, диагнозов, анализов, лекарств, лечебных мероприятий и мониторинга. Врач просматривает историю пребывания. Оператор исправляет сведения о пребывании. Аналитик изучает агрегированные показатели отделений. Аудитор контролирует изменения. Данные позволяют оценивать длительность пребывания и объём зарегистрированных событий, но не предназначены для принятия клинических решений. Источник обезличен; отсутствие записи может означать отсутствие интерфейса сбора данных.

Единица учёта — пребывание, а не человек. uniquepid может повторяться. События вынесены в отдельные таблицы, чтобы не дублировать данные пребывания. Целые идентификаторы используются для связей, text для категорий и исходного возраста (включая > 89), double precision для численных анализов. Смещения — минуты относительно поступления в отделение, отрицательные значения событий допустимы.

| Источник | Сущность | Атрибут | Тип | Пример (условный) | Обяз. | Уник. | Категория / связь |
|---|---|---|---|---|---|---|---|
| hospital.csv.gz | hospital | hospitalid | integer | 1 | Да | Да | Открытые обезличенные; PK |
| hospital.csv.gz | hospital | region | text | пример | Нет | Нет | Открытые обезличенные; атрибут |
| hospital.csv.gz | hospital | numbedscategory | text | 100 - 249 | Нет | Нет | Открытые обезличенные; атрибут |
| hospital.csv.gz | hospital | teachingstatus | text | пример | Нет | Нет | Открытые обезличенные; атрибут |
| patient.csv.gz | patient | patientunitstayid | integer | 1 | Да | Да | Открытые обезличенные; PK |
| patient.csv.gz | patient | hospitalid | integer | 1 | Да | Нет | Открытые обезличенные; FK |
| patient.csv.gz | patient | uniquepid | text | пример | Да | Нет | Открытые обезличенные; атрибут |
| patient.csv.gz | patient | age | text | 65 | Нет | Нет | Открытые обезличенные; атрибут |
| patient.csv.gz | patient | gender | text | Female | Нет | Нет | Открытые обезличенные; атрибут |
| patient.csv.gz | patient | unittype | text | пример | Нет | Нет | Открытые обезличенные; атрибут |
| patient.csv.gz | patient | unitdischargeoffset | integer | 1 | Нет | Нет | Открытые обезличенные; атрибут |
| patient.csv.gz | patient | unitdischargestatus | text | Alive | Нет | Нет | Открытые обезличенные; атрибут |
| diagnosis.csv.gz | diagnosis | diagnosisid | bigint | 1 | Да | Да | Открытые обезличенные; PK |
| diagnosis.csv.gz | diagnosis | patientunitstayid | integer | 1 | Да | Нет | Открытые обезличенные; FK |
| diagnosis.csv.gz | diagnosis | diagnosisoffset | integer | 1 | Нет | Нет | Открытые обезличенные; атрибут |
| diagnosis.csv.gz | diagnosis | diagnosisstring | text | пример | Нет | Нет | Открытые обезличенные; атрибут |
| diagnosis.csv.gz | diagnosis | icd9code | text | пример | Нет | Нет | Открытые обезличенные; атрибут |
| lab.csv.gz | lab | labid | bigint | 1 | Да | Да | Открытые обезличенные; PK |
| lab.csv.gz | lab | patientunitstayid | integer | 1 | Да | Нет | Открытые обезличенные; FK |
| lab.csv.gz | lab | labresultoffset | integer | 1 | Нет | Нет | Открытые обезличенные; атрибут |
| lab.csv.gz | lab | labname | text | glucose | Нет | Нет | Открытые обезличенные; атрибут |
| lab.csv.gz | lab | labresult | double precision | 98.5 | Нет | Нет | Открытые обезличенные; атрибут |
| medication.csv.gz | medication | medicationid | bigint | 1 | Да | Да | Открытые обезличенные; PK |
| medication.csv.gz | medication | patientunitstayid | integer | 1 | Да | Нет | Открытые обезличенные; FK |
| medication.csv.gz | medication | drugname | text | пример | Нет | Нет | Открытые обезличенные; атрибут |
| medication.csv.gz | medication | drugstartoffset | integer | 1 | Нет | Нет | Открытые обезличенные; атрибут |
| medication.csv.gz | medication | drugstopoffset | integer | 1 | Нет | Нет | Открытые обезличенные; атрибут |
| treatment.csv.gz | treatment | treatmentid | bigint | 1 | Да | Да | Открытые обезличенные; PK |
| treatment.csv.gz | treatment | patientunitstayid | integer | 1 | Да | Нет | Открытые обезличенные; FK |
| treatment.csv.gz | treatment | treatmentoffset | integer | 1 | Нет | Нет | Открытые обезличенные; атрибут |
| treatment.csv.gz | treatment | treatmentstring | text | пример | Нет | Нет | Открытые обезличенные; атрибут |
| vitalPeriodic.csv.gz | vitalperiodic | vitalperiodicid | bigint | 1 | Да | Да | Открытые обезличенные; PK |
| vitalPeriodic.csv.gz | vitalperiodic | patientunitstayid | integer | 1 | Да | Нет | Открытые обезличенные; FK |
| vitalPeriodic.csv.gz | vitalperiodic | observationoffset | integer | 1 | Нет | Нет | Открытые обезличенные; атрибут |
| vitalPeriodic.csv.gz | vitalperiodic | heartrate | integer | 1 | Нет | Нет | Открытые обезличенные; атрибут |
| vitalPeriodic.csv.gz | vitalperiodic | sao2 | integer | 1 | Нет | Нет | Открытые обезличенные; атрибут |
| vitalPeriodic.csv.gz | vitalperiodic | respiration | integer | 1 | Нет | Нет | Открытые обезличенные; атрибут |
| vitalAperiodic.csv.gz | vitalaperiodic | vitalaperiodicid | bigint | 1 | Да | Да | Открытые обезличенные; PK |
| vitalAperiodic.csv.gz | vitalaperiodic | patientunitstayid | integer | 1 | Да | Нет | Открытые обезличенные; FK |
| vitalAperiodic.csv.gz | vitalaperiodic | observationoffset | integer | 1 | Нет | Нет | Открытые обезличенные; атрибут |
| vitalAperiodic.csv.gz | vitalaperiodic | noninvasivesystolic | real | 1 | Нет | Нет | Открытые обезличенные; атрибут |
| vitalAperiodic.csv.gz | vitalaperiodic | noninvasivediastolic | real | 1 | Нет | Нет | Открытые обезличенные; атрибут |

В реальной системе идентификаторы и клинические сведения относятся к защищаемым данным о здоровье (152-ФЗ, ст. 10; 323-ФЗ, ст. 13). В демо нет прямых идентификаторов. Коммерческая тайна в источнике не установлена; внутренние показатели больниц могут охраняться при установленном режиме. audit_log и import_run — служебные таблицы проекта.

## Источник и объём данных

eICU Collaborative Research Database Demo 2.0.1, PhysioNet, DOI 10.13026/4mxk-na84, ODbL 1.0. https://physionet.org/content/eicu-crd-demo/2.0.1/. Фактически загружено 2485286 записей восьми CSV-файлов; 2520 пребываний.

## Назначение сущностей

| Таблица | Назначение | Ключевые атрибуты |
|---|---|---|
| hospital | Справочник больниц | hospitalid (PK), region |
| patient | Пребывания в отделениях | patientunitstayid (PK), hospitalid (FK), unittype |
| diagnosis | Записанные диагнозы | diagnosisid (PK), patientunitstayid (FK), diagnosisstring |
| lab | Лабораторные измерения | labid (PK), patientunitstayid (FK), labname, labresult |
| medication | Назначения лекарств | medicationid (PK), patientunitstayid (FK), drugname |
| treatment | Лечебные мероприятия | treatmentid (PK), patientunitstayid (FK), treatmentstring |
| vitalperiodic | Регулярные измерения | vitalperiodicid (PK), patientunitstayid (FK), heartrate |
| vitalaperiodic | Нерегулярные измерения | vitalaperiodicid (PK), patientunitstayid (FK), noninvasivesystolic |
| audit_log | Журнал изменений | id (PK), actor, happened_at, operation |
| import_run | Журнал загрузок | id (PK), source_version, loaded_at, row_counts |

Служебные таблицы формируются в самой БД, а не загружаются из CSV.

## Обоснование структуры и ограничений

PK однозначно определяет запись, FK связывает клинические события с пребыванием, а пребывание — с больницей. NOT NULL требуется для ключей и обязательных служебных полей. UNIQUE не допускает повторения пары версии источника и времени загрузки; CHECK ограничивает допустимые операции аудита. Отдельные таблицы событий позволяют хранить произвольное число измерений на одно пребывание без повторения сведений о больнице и пациенте. Тип real для неинвазивного давления выбран согласно документации источника: https://eicu.mit.edu/eicutables/vitalaperiodic/. B-tree по hospitalid в patient помогает соединять и фильтровать пребывания по больнице. Дополнительные индексы создаются при сравнении производительности, чтобы замер до их создания был корректным.
