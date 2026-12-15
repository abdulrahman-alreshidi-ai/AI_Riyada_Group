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


# =====================================================
# تحليل الفنادق
# =====================================================

# قراءة بيانات حجوزات الفنادق
cursor.execute("""
    SELECT *
    FROM hotel_bookings
""")

hotel_rows = cursor.fetchall()
hotel_df = pd.DataFrame(hotel_rows)

# عرض عدد الحجوزات
print("\nTotal Hotel Bookings:", hotel_df.shape[0])

# حساب الإيرادات والأرباح
hotel_revenue = hotel_df["revenue"].sum()
hotel_profit = hotel_df["profit"].sum()

print("Hotel Revenue:", round(hotel_revenue, 2))
print("Hotel Profit:", round(hotel_profit, 2))

# تحليل الفنادق حسب نوع الغرفة
hotel_by_room = (
    hotel_df
    .groupby("room_type")
    .agg(
        total_bookings=("booking_id", "count"),
        total_revenue=("revenue", "sum"),
        total_profit=("profit", "sum"),
        average_rating=("rating", "mean")
    )
    .round(2)
    .sort_values(by="total_revenue", ascending=False)
)

# عرض النتائج
print("\nHotels by Room Type:")
print(hotel_by_room)


# =====================================================
# تحليل القطاع الصحي
# =====================================================

# قراءة بيانات الزيارات الصحية
cursor.execute("""
    SELECT *
    FROM healthcare_visits
""")

health_rows = cursor.fetchall()
health_df = pd.DataFrame(health_rows)

# حساب عدد الزيارات
print("\nTotal Healthcare Visits:", health_df.shape[0])

# حساب الإيرادات والأرباح
health_revenue = health_df["revenue"].sum()
health_profit = health_df["profit"].sum()

print("Healthcare Revenue:", round(health_revenue, 2))
print("Healthcare Profit:", round(health_profit, 2))

# تحليل الأقسام الطبية
health_by_department = (
    health_df
    .groupby("department")
    .agg(
        total_visits=("visit_id", "count"),
        total_revenue=("revenue", "sum"),
        total_profit=("profit", "sum"),
        average_waiting_time=("waiting_time_minutes", "mean"),
        average_satisfaction=("satisfaction_score", "mean")
    )
    .round(2)
    .sort_values(by="total_revenue", ascending=False)
)

# عرض النتائج
print("\nHealthcare by Department:")
print(health_by_department)


# =====================================================
# تحليل النقل
# =====================================================

# قراءة بيانات رحلات النقل
cursor.execute("""
    SELECT *
    FROM transport_trips
""")

transport_rows = cursor.fetchall()
transport_df = pd.DataFrame(transport_rows)

# حساب عدد الرحلات
print("\nTotal Transport Trips:", transport_df.shape[0])

# حساب الإيرادات والأرباح
transport_revenue = transport_df["revenue"].sum()
transport_profit = transport_df["profit"].sum()

print("Transport Revenue:", round(transport_revenue, 2))
print("Transport Profit:", round(transport_profit, 2))

# تحليل النقل حسب المسار
transport_by_route = (
    transport_df
    .groupby(["origin", "destination"])
    .agg(
        total_trips=("trip_id", "count"),
        total_revenue=("revenue", "sum"),
        total_cost=("total_cost", "sum"),
        total_profit=("profit", "sum")
    )
    .round(2)
    .sort_values(by="total_profit", ascending=False)
)

# عرض النتائج
print("\nTransport by Route:")
print(transport_by_route)


# =====================================================
# تحليل الاستثمارات
# =====================================================

# قراءة بيانات الاستثمارات
cursor.execute("""
    SELECT *
    FROM investments
""")

investment_rows = cursor.fetchall()
investment_df = pd.DataFrame(investment_rows)

# حساب عدد الاستثمارات
print("\nTotal Investments:", investment_df.shape[0])

# حساب إجمالي الاستثمار والربح أو الخسارة
total_invested = investment_df["invested_amount"].sum()
total_profit_loss = investment_df["profit_loss"].sum()

print("Total Invested:", round(total_invested, 2))
print("Profit / Loss:", round(total_profit_loss, 2))

# تحليل الاستثمارات حسب نوع الأصل
investments_by_type = (
    investment_df
    .groupby("asset_type")
    .agg(
        total_investments=("investment_id", "count"),
        total_invested=("invested_amount", "sum"),
        current_value=("current_value", "sum"),
        profit_loss=("profit_loss", "sum"),
        average_return=("return_rate", "mean")
    )
    .round(2)
    .sort_values(by="profit_loss", ascending=False)
)

# عرض النتائج
print("\nInvestments by Asset Type:")
print(investments_by_type)


# =====================================================
# إغلاق الاتصال
# =====================================================

# إغلاق المؤشر
cursor.close()

# إغلاق الاتصال بقاعدة البيانات
connection.close()