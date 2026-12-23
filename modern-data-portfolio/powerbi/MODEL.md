# Power BI model

1. Get Data > PostgreSQL (or DuckDB via ODBC) > load `marts.fct_sales`, `dim_date`, `dim_product`, `dim_customer`.
2. Relationships (single direction, many-to-one): fct_sales[date_key] -> dim_date[date_key], fct_sales[product_id] -> dim_product[product_id], fct_sales[customer_id] -> dim_customer[customer_id].
3. Mark `dim_date` as the date table (column `date_day`).
4. Paste the measures from `measures.dax`.
5. Report pages: Overview (KPI cards + monthly trend), Category (matrix by category x month), Refunds (refund rate by state).
6. Publish to the Power BI service and add a screenshot to `docs/` in this repo.
