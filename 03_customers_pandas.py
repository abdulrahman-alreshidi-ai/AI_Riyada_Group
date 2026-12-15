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

# قراءة بيانات العملاء من قاعدة البيانات
cursor.execute("""
    SELECT *
    FROM customers
""")

customers_rows = cursor.fetchall()

# تحويل بيانات العملاء إلى DataFrame
customers_df = pd.DataFrame(customers_rows)

# عرض أول 5 عملاء
print(customers_df.head())

# عرض عدد الصفوف والأعمدة
print("Rows:", customers_df.shape[0])
print("Columns:", customers_df.shape[1])


# حساب عدد العملاء حسب المدينة
customers_by_city = (
    customers_df
    .groupby("city")
    .size()
    .sort_values(ascending=False)
)

# عرض عدد العملاء حسب المدينة
print("\nCustomers by City:")
print(customers_by_city)



#حساب عدد العملاء حسب الجنس
customers_by_gender = (
    customers_df
    .groupby("gender")
    .size()
    .sort_values(ascending=False)
)


#عرض عدد العملاء حسب الجنس
print("\nCustomer by Gender")
print(customers_by_gender)



# حساب متوسط عمر العملاء
average_age = customers_df["age"].mean()

# حساب أصغر عمر
minimum_age = customers_df["age"].min()

# حساب أكبر عمر
maximum_age = customers_df["age"].max()

# عرض النتائج
print("\nCustomer Age Analysis:")
print("Average Age:", round(average_age, 2))
print("Minimum Age:", minimum_age)
print("Maximum Age:", maximum_age)



# إنشاء فئات عمرية للعملاء
customers_df["age_group"] = pd.cut(
 customers_df["age"],
    bins=[17, 25, 35, 45, 55, 100],
    labels=["18-25", "26-35", "36-45", "46-55", "56+"]
)

# حساب عدد العملاء في كل فئة عمرية
customers_by_age_group = (
    customers_df
    .groupby("age_group", observed=False)
    .size()
    .sort_values(ascending=False)
)

# عرض عدد العملاء حسب الفئة العمرية
print("\nCustomers by Age Group:")
print(customers_by_age_group)



# =====================================================
# تحليل العملاء الجدد حسب الشهر
# =====================================================

# تحويل تاريخ التسجيل إلى نوع تاريخ
customers_df["registration_date"] = pd.to_datetime(
    customers_df["registration_date"]
)

# إنشاء عمود السنة والشهر
customers_df["registration_month"] = (
    customers_df["registration_date"]
    .dt.to_period("M")
)

# حساب عدد العملاء الجدد في كل شهر
new_customers_by_month = (
    customers_df
    .groupby("registration_month")
    .size()
    .sort_index()
)

# عرض النتائج
print("\nNew Customers by Month:")
print(new_customers_by_month)


# =====================================================
# أفضل 10 عملاء حسب الإنفاق
# =====================================================

# قراءة بيانات المبيعات المطلوبة
cursor.execute("""
    SELECT sale_id, customer_id, total_amount
    FROM sales
""")

sales_rows = cursor.fetchall()

# تحويل بيانات المبيعات إلى DataFrame
sales_df = pd.DataFrame(sales_rows)

# ربط العملاء بالمبيعات
customer_sales = customers_df.merge(
    sales_df,
    on="customer_id",
    how="inner"
)

# حساب إجمالي إنفاق كل عميل
top_customers = (
    customer_sales
    .groupby(
        ["customer_id", "customer_name", "city"]
    )
    .agg(
        total_spent=("total_amount", "sum"),
        total_transactions=("sale_id", "count")
    )
    .round(2)
    .sort_values(
        by="total_spent",
        ascending=False
    )
    .head(10)
)

# عرض أفضل 10 عملاء
print("\nTop 10 Customers by Spending:")
print(top_customers)



# إغلاق الاتصال
cursor.close()
connection.close()