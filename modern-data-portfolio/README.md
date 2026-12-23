# Modern Data Portfolio — dbt + PostgreSQL + Snowflake + Fabric + Power BI

A small retail analytics warehouse built the way a production team would build it:
raw data → **staging** (clean, typed, de-duplicated) → **marts** (star schema) → **Power BI**.
The same dbt project runs on **DuckDB** (local, zero cost), **PostgreSQL** and **Snowflake**.

## What it shows
| Skill | Where |
|---|---|
| dbt modelling, sources→staging→marts, ref graph | `models/` |
| Data tests (unique, not_null, accepted_values, relationships) + custom SQL tests | `models/*/_*.yml`, `tests/` |
| Late-arriving duplicate handling (window functions) | `models/staging/stg_orders.sql` |
| Star schema (fact + 3 dimensions) + aggregated mart | `models/marts/` |
| Cross-database macros (DuckDB / PostgreSQL / Snowflake) | `macros/portable.sql` |
| PostgreSQL views, PL/pgSQL stored procedure (idempotent upsert + audit), reconciliation function | `postgres/` |
| Microsoft Fabric Lakehouse load (PySpark, Bronze→Silver Delta) | `fabric/lakehouse_load.py` |
| Power BI model + DAX measures (YoY, refund rate) | `powerbi/` |
| CI: dbt build on every push | `.github/workflows/dbt.yml` |

## Run it (5 minutes, free)
```bash
pip install dbt-duckdb
python scripts/generate_seeds.py         # 300 customers, 60 products, ~4,000 orders (+ duplicates)
export DBT_PROFILES_DIR=.                 # Windows PowerShell: $env:DBT_PROFILES_DIR="."
dbt build --target duckdb                 # 3 seeds, 8 models, 20 tests -> PASS=31
dbt docs generate && dbt docs serve       # lineage graph
```

### PostgreSQL
```bash
pip install dbt-postgres
export PG_HOST=localhost PG_USER=postgres PG_PASSWORD=... PG_DB=retail
dbt build --target postgres
psql -d retail -f postgres/01_schema.sql -f postgres/02_views.sql -f postgres/03_procedures.sql -f postgres/04_smoke_test.sql
```
`04_smoke_test.sql` proves the upsert procedure is idempotent: first load `(2 in, 1 upserted, 1 rejected)`, re-load `(1 in, 0 upserted, 0 rejected)`.

### Snowflake (30-day free trial)
`pip install dbt-snowflake`, set `SNOWFLAKE_ACCOUNT/USER/PASSWORD`, `dbt build --target snowflake`.

### Microsoft Fabric (free trial capacity)
Upload `seeds/*.csv` to a Lakehouse `Files/raw`, paste `fabric/lakehouse_load.py` into a notebook, run.

## Verification log (fill in as you run each target)
| Target | Result | Date |
|---|---|---|
| DuckDB | PASS=31 | |
| PostgreSQL 16 | PASS=31, smoke test OK | |
| Snowflake | | |
| Fabric | | |
| Power BI report published | | |
