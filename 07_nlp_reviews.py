import os
import pandas as pd
import mysql.connector


from dotenv import load_dotenv

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report



# تحميل بيانات الاتصال من ملف .env
load_dotenv()

# الاتصال بقاعدة البيانات
connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

# التأكد من نجاح الاتصال
if connection.is_connected():
    print("Connected to MySQL successfullt!")



# إنشاء المؤشر لتنفيذ أوامر SQL
cursor = connection.cursor(dictionary=True)


# قراءة بيانات التقييمات
cursor.execute("""
    SELECT review_text, sentiment_label 
    FROM customer_reviews
    WHERE review_text IS NOT NULL
    AND sentiment_label IS NOT NULL
    """)

# جلب النتائج
reviews_rows = cursor.fetchall()

# تحويل البيانات إلى DataFrame
reviews_df = pd.DataFrame(reviews_rows)

# عرض أول 5 صفوف
print(reviews_df.head())


# تحديد المدخلات التي سيتعلم منها النموذج
X = reviews_df["review_text"]

# تحديد التصنيف الصحيح لكل تقييم
y = reviews_df["sentiment_label"]

# عرض عدد النصوص والتصنيفات
print("Number of reviews:", len(X))
print("Number of labels:", len(y))




# تقسيم البيانات إلى تدريب واختبار

X_train, X_test, y_train, y_test, = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

# عرض عدد بيانات التدريب والاختبار
print("Training reviews:", len(X_train))
print("Testing reviews:", len(y_test))




# إنشاء أداة لتحويل النصوص إلى أرقام
vectorizer = TfidfVectorizer(max_features=5000)

# تعليم الأداة من بيانات التدريب وتحويلها إلى أرقام
X_train_tfidf = vectorizer.fit_transform(X_train)

# تحويل بيانات الاختبار باستخدام نفس الكلمات التي تعلمتها الأداة
X_test_tfidf = vectorizer.transform(X_test)



# إنشاء نموذج تصنيف المشاعر
model = LogisticRegression(max_iter=1000)

# تدريب النموذج على بيانات التدريب
model.fit(X_train_tfidf, y_train)





# توقع المشاعر لبيانات الاختبار
y_pred = model.predict(X_test_tfidf)

# حساب دقة النموذج
accuracy = accuracy_score(y_test, y_pred)

# عرض الدقة
print("Model Accuracy:", round(accuracy * 100, 2), "%")

# عرض تقرير أداء النموذج
print(classification_report(y_test, y_pred))




# كتابة تقييم جديد لتجربة النموذج
new_review = ["The service was excellent and very fast"]

# تحويل التقييم الجديد إلى أرقام
new_review_tfidf = vectorizer.transform(new_review)

# توقع مشاعر التقييم
prediction = model.predict(new_review_tfidf)

# عرض النتيجة
print("New Review:", new_review[0])
print("Predicted Sentiment:", prediction[0])