# Поток данных

```mermaid
flowchart LR
    CSV --> Python --> PostgreSQL
    Doctor --> PostgreSQL
    Operator --> PostgreSQL
    PostgreSQL --> Audit
    PostgreSQL --> Mart
    Analyst --> Mart
    Mart --> pandas --> Export
```

Исходник: [data_flow.dot](data_flow.dot).
