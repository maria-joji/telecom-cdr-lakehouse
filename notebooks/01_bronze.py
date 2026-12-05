# Databricks notebook source
import uuid
from pyspark.sql import functions as F
base="/Volumes/workspace/telecom/raw"
src=f"{base}/cdr"
chk=f"{base}/_checkpoints/bronze_cdr"
target="workspace.telecom.bronze_cdr"
run_id=str(uuid.uuid4())

# COMMAND ----------

raw=(spark.readStream.format("cloudFiles")
     .option("cloudFiles.format","csv")
     .option("header",True)
     .option("cloudFiles.schemaLocation",chk)
     .load(src))

bronze=(raw.withColumn("file_name",F.col("_metadata.file_name"))
        .withColumn("ingest_ts",F.current_timestamp())
        .withColumn("run_id",F.lit(run_id)))
(bronze.writeStream
 .option("checkpointLocation",chk)
 .trigger(availableNow=True)
 .toTable(target)
 .awaitTermination())

# COMMAND ----------

spark.sql(f"SELECT file_name, COUNT(*) AS rows FROM {target} GROUP BY file_name ORDER BY file_name").show()
spark.sql(f"SELECT COUNT(*) FROM {target}").show()

# COMMAND ----------

spark.sql("select count(*) from workspace.telecom.bronze_cdr").show()
spark.sql("DESCRIBE HISTORY workspace.telecom.bronze_cdr").select("version","timestamp","operation").show(truncate=False)
spark.table("workspace.telecom.bronze_cdr").printSchema()
          