from pyspark.sql import SparkSession
import time

spark = SparkSession.builder \
    .appName("NormalAggregation") \
    .master("local[*]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

df = spark.read.csv("file:///root/xiao/skew_data.txt", schema="key STRING, value STRING")

# 触发聚合计算
result = df.groupBy("key").count()

# 打印结果
result.show(10)

# 睡眠 5 分钟，趁这段时间去浏览器看 Spark UI 的长尾效应
print("任务计算完毕，休眠 300 秒，赶紧去看 Spark UI...")
time.sleep(300)

spark.stop()
