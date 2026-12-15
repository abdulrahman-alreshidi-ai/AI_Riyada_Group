import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv

# تحميل بيانات الاتصال من ملف .env
load_dotenv()

# الاتصال بقاعدة بيانات MySQL
connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

# إنشاء المؤشر لإرسال أوامر SQL
cursor = connection.cursor(dictionary=True)

# قراءة بيانات تقييمات العملاء
cursor.execute("""
    SELECT *
    FROM customer_reviews
""")

reviews_rows = cursor.fetchall()
reviews_df = pd.DataFrame(reviews_rows)

# عرض أول 5 تقييمات
print("\nFirst 5 Reviews:")
print(reviews_df.head())

# عرض عدد الصفوف والأعمدة
print("\nRows:", reviews_df.shape[0])
print("Columns:", reviews_df.shape[1])


# =====================================================
# نظرة عامة على التقييمات
# =====================================================

# حساب متوسط التقييم
average_rating = reviews_df["rating"].mean()

# حساب أقل وأعلى تقييم
minimum_rating = reviews_df["rating"].min()
maximum_rating = reviews_df["rating"].max()

# عرض النتائج
print("\nReviews Overview:")
print("Average Rating:", round(average_rating, 2))
print("Minimum Rating:", minimum_rating)
print("Maximum Rating:", maximum_rating)


# =====================================================
# تحليل التقييمات حسب المشاعر
# =====================================================

# حساب عدد التقييمات حسب نوع المشاعر
reviews_by_sentiment = (
    reviews_df
    .groupby("sentiment_label")
    .size()
    .sort_values(ascending=False)
)

# عرض النتائج
print("\nReviews by Sentiment:")
print(reviews_by_sentiment)


# =====================================================
# تحليل المواضيع السلبية
# =====================================================

# اختيار التقييمات السلبية فقط
negative_reviews = reviews_df[
    reviews_df["sentiment_label"] == "Negative"
]

# حساب أكثر المواضيع السلبية تكراراً
negative_topics = (
    negative_reviews
    .groupby("topic_label")
    .size()
    .sort_values(ascending=False)
)

# عرض النتائج
print("\nNegative Review Topics:")
print(negative_topics)


# =====================================================
# تحليل التقييمات حسب الموضوع
# =====================================================

# حساب عدد ومتوسط التقييم لكل موضوع
reviews_by_topic = (
    reviews_df
    .groupby("topic_label")
    .agg(
        total_reviews=("review_id", "count"),
        average_rating=("rating", "mean")
    )
    .round(2)
    .sort_values(by="total_reviews", ascending=False)
)

# عرض النتائج
print("\nReviews by Topic:")
print(reviews_by_topic)


# =====================================================
# تحليل التقييمات شهرياً
# =====================================================

# تحويل تاريخ التقييم إلى نوع تاريخ
reviews_df["review_date"] = pd.to_datetime(
    reviews_df["review_date"]
)

# إنشاء عمود الشهر
reviews_df["review_month"] = (
    reviews_df["review_date"]
    .dt.to_period("M")
)

# حساب عدد ومتوسط التقييمات لكل شهر
monthly_reviews = (
    reviews_df
    .groupby("review_month")
    .agg(
        total_reviews=("review_id", "count"),
        average_rating=("rating", "mean")
    )
    .round(2)
)

# عرض النتائج
print("\nMonthly Reviews:")
print(monthly_reviews)


# =====================================================
# إغلاق الاتصال
# =====================================================

# إغلاق المؤشر
cursor.close()

# إغلاق الاتصال بقاعدة البيانات
connection.close()