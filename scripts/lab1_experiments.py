"""LAB 1: thực nghiệm thay đổi bắt buộc (10 nhóm) + mở rộng E1 (local[1] vs local[2]) + E2 (truy vấn tự thiết kế)."""
import csv
import json
import os
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path
from pyspark.sql import SparkSession, functions as F
from common import ROOT

os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable


def make_spark(master: str, name: str) -> SparkSession:
    return (
        SparkSession.builder.appName(name)
        .master(master)
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.driver.memory", "2g")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )


def run_smoke_10_groups():
    spark = make_spark("local[2]", "ADM-Lab1-Smoke-10")
    try:
        df = spark.range(0, 10000).withColumn("group_id", F.col("id") % 10)
        summary = [
            (int(r["group_id"]), int(r["count"]))
            for r in df.groupBy("group_id").count().orderBy("group_id").collect()
        ]
        assert len(summary) == 10 and all(c == 1000 for _, c in summary)
        return {"rows": df.count(), "partitions": df.rdd.getNumPartitions(), "groups": summary}
    finally:
        spark.stop()


def run_e1_benchmark():
    results = {}
    for master in ["local[1]", "local[2]"]:
        spark = make_spark(master, f"ADM-Lab1-E1-{master}")
        try:
            def workload():
                df = spark.range(0, 1_000_000).withColumn("g", F.col("id") % 20)
                return df.groupBy("g").agg(F.sum("id").alias("s"), F.count("*").alias("n")).collect(), df.rdd.getNumPartitions()

            # Warmup
            _, parts = workload()
            times = []
            for _ in range(3):
                t0 = time.perf_counter()
                workload()
                times.append(round(time.perf_counter() - t0, 4))
            results[master] = {
                "partitions": parts,
                "runs_sec": times,
                "median_sec": round(statistics.median(times), 4),
            }
        finally:
            spark.stop()
    return results


def run_e2_query():
    csv_path = ROOT / "data" / "raw" / "hour.csv"
    spark = make_spark("local[2]", "ADM-Lab1-E2-Query")
    try:
        df = spark.read.csv(str(csv_path), header=True, inferSchema=True)
        work_df = (
            df.filter(F.col("workingday") == 1)
            .groupBy("hr")
            .agg(
                F.count("*").alias("n"),
                F.round(F.avg("cnt"), 2).alias("avg_cnt"),
                F.max("cnt").alias("max_cnt"),
            )
            .orderBy(F.desc("avg_cnt"))
        )
        spark_rows = [r.asDict() for r in work_df.collect()]
    finally:
        spark.stop()

    # Independent Python verification
    buckets = defaultdict(list)
    with csv_path.open(newline="", encoding="utf-8") as fp:
        for row in csv.DictReader(fp):
            if int(row["workingday"]) == 1:
                buckets[int(row["hr"])].append(int(row["cnt"]))

    py_check = {}
    for hr in [8, 17, 18]:
        vals = buckets[hr]
        py_check[str(hr)] = {
            "n": len(vals),
            "avg_cnt": round(sum(vals) / len(vals), 2),
            "max_cnt": max(vals),
        }
    return {"spark_workingday_top10": spark_rows[:10], "spark_workingday_all": spark_rows, "python_verify": py_check}


if __name__ == "__main__":
    out = {
        "smoke_10_groups": run_smoke_10_groups(),
        "e1_parallelism": run_e1_benchmark(),
        "e2_custom_query": run_e2_query(),
    }
    out_path = ROOT / "reports" / "lab1_experiments.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Saved", out_path)
