# Microsoft Fabric notebook (PySpark): load the seed CSVs into a Lakehouse as Delta tables,
# following the same Bronze -> Silver pattern as the dbt staging layer.
# Run inside a Fabric notebook attached to a Lakehouse (upload seeds/ to Files/raw first).
from pyspark.sql import functions as F, Window

raw = "Files/raw"
for name in ["raw_customers", "raw_products", "raw_orders"]:
    (spark.read.option("header", True).option("inferSchema", True).csv(f"{raw}/{name}.csv")
         .withColumn("_ingested_at", F.current_timestamp())
         .write.mode("overwrite").format("delta").saveAsTable(f"bronze_{name}"))

orders = spark.table("bronze_raw_orders")
w = Window.partitionBy("order_id").orderBy(F.col("loaded_at").desc())
silver_orders = (orders.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")
                       .withColumn("status", F.lower("status")))
silver_orders.write.mode("overwrite").format("delta").saveAsTable("silver_orders")

assert silver_orders.groupBy("order_id").count().filter("count > 1").count() == 0, "duplicate orders in silver"
print("silver_orders rows:", silver_orders.count())
