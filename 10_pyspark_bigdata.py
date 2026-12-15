# استدعاء مكتبة PySpark
from pyspark.sql import SparkSession



# إنشاء جلسة Spark
spark = (
    SparkSession.builder
    .appName("AI Riyada Big Data Analysis")
    .getOrCreate()
)

# التأكد من تشغيل Spark
print("Spark started successfully!")




# قراءة ملف CSV باستخدام PySpark
df = spark.read.csv(
    "future_sales_forecast.csv",
    header=True,
    inferSchema=True
)

# عرض أول الصفوف
df.show()

# عرض أنواع الأعمدة
df.printSchema()