import os
import pandas as pd
import mysql.connector

from dotenv import load_dotenv

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans


# تحميل بيانات الاتصال من ملف .env
load_dotenv()

# الاتصال بقاعدة البيانات
connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

# إنشاء المؤشر لتنفيذ أوامر SQL
cursor = connection.cursor(dictionary=True)

# حساب سلوك الشراء لكل عميل
cursor.execute("""
    SELECT
        customer_id,
        SUM(total_amount) AS total_spending,
        COUNT(sale_id) AS transaction_count,
        AVG(total_amount) AS average_purchase
    FROM sales
    GROUP BY customer_id 
""")

# جلب النتائج
customer_rows = cursor.fetchall()

# تحويل البيانات إلى DataFrame
customers_df = pd.DataFrame(customer_rows)

# عرض أول 10 عملاء
print(customers_df.head(10))






features = customers_df[
    [
        "total_spending",
        "transaction_count",
        "average_purchase"
    ]
].astype(float)


# إنشاء أداة توحيد المقاييس
scaler = StandardScaler()

# تعلم المقاييس وتحويل البيانات
scaled_features = scaler.fit_transform(features)

# تحويل البيانات الجديدة إلى DataFrame لعرضها
scaled_df = pd.DataFrame(
    scaled_features,
    columns=features.columns
)

# عرض البيانات بعد توحيد المقاييس
print("\nScaled Data:")
print(scaled_df.head(10))




# إنشاء نموذج K-Means بثلاث مجموعات
kmeans = KMeans(
    n_clusters=3,
    random_state=42,
    n_init=10
)

# تدريب الخوارزمية وتحديد مجموعة كل عميل
customers_df["cluster"] = kmeans.fit_predict(scaled_features)

# عرض أول 10 عملاء مع رقم المجموعة
print("\nCustomer Clusters:")
print(
    customers_df[
        [
            "customer_id",
            "total_spending",
            "transaction_count",
            "average_purchase",
            "cluster"
        ]
    ].head(10)
)






# حساب متوسط خصائص كل مجموعة
cluster_summary = customers_df.groupby("cluster").agg(
    average_spending=("total_spending", "mean"),
    average_transactions=("transaction_count", "mean"),
    average_purchase=("average_purchase", "mean"),
    customer_count=("customer_id", "count")
)

# عرض ملخص المجموعات
print("\nCluster Summary:")
print(cluster_summary)





# تحديد اسم كل مجموعة
segment_map = {
    0: "Regular",
    1: "Medium",
    2: "VIP"
}

# إضافة اسم شريحة العميل
customers_df["segment"] = customers_df["cluster"].map(segment_map)

# عرض أول 10 عملاء بعد إضافة اسم الشريحة
print("\nCustomer Segments:")
print(
    customers_df[
        [
            "customer_id",
            "total_spending",
            "transaction_count",
            "average_purchase",
            "cluster",
            "segment"
        ]
    ].head(10)
)



# حساب عدد العملاء في كل شريحة
segment_counts = customers_df["segment"].value_counts()

# عرض عدد العملاء في كل شريحة
print("\nSegment Counts:")
print(segment_counts)

# حفظ نتائج تقسيم العملاء في ملف CSV
customers_df.to_csv(
    "customer_segments.csv",
    index=False
)


# إغلاق الاتصال بقاعدة البيانات
cursor.close()
connection.close()

print("\nCustomer segmentation completed successfully!")