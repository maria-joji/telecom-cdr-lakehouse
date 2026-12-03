# Databricks notebook source
base="/Volumes/workspace/telecom/raw"
df=spark.read.option("header",True).csv(f"{base}/cdr/cdr_20261001.csv")
df.printSchema()
print(df.count())
df.show(5,truncate=False)

# COMMAND ----------

from pyspark.sql import functions as F
total=df.count()
distinct_ids=df.select("call_id").distinct().count()
print("rows:",total, "|distinct_call_ids:", distinct_ids, "|duplicates:",total-distinct_ids)
null_customer_count=df.filter(F.col("customer_id").isNull()).count()
print("null_customer_id:",null_customer_count)
print("negative_duration:",df.filter(F.col("duration_sec").cast("int")<0).count())
print("late-arriving (start_time before 1 Oct):",df.filter(F.to_date("start_time")<"2026-10-01").count())
df.groupBy("call_type").count().show()
df.groupBy("status").count().show()

# COMMAND ----------

