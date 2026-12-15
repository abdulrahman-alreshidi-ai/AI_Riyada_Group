import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv
from numpy.ma.extras import average

load_dotenv()

connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = connection.cursor(dictionary=True)

cursor.execute("""
    SELECT *
    FROM sales
""")

rows = cursor.fetchall()

df = pd.DataFrame(rows)

print(df.head())

print("Rows:", df.shape[0])
print("Columns:", df.shape[1])


#هنا نضيف تحليل الإيرادات
total_revenue = df["total_amount"].sum()
print("Total Revenue:", round(total_revenue, 2))

#وهنا تحليل الأرباح
total_profit = df["profit"].sum()
print("Total profit:", round(total_profit, 2))

average_sale = df["total_amount"].mean()
print("Average Sale:", round(average_sale, 2))

max_sale = df["total_amount"].max()
min_sale = df["total_amount"].min()

#اكبر قيمة و اصغر
print("Maximum Sale:", round(max_sale, 2))
print("Minimum Sale:", round(min_sale, 2))





# Read branches data "قرات بيانات الفروع"
cursor.execute("""
    SELECT branch_id, branch_name, city
    FROM branches
""")

branches_rows = cursor.fetchall()
branches_df = pd.DataFrame(branches_rows)

# Connect sales with branches
sales_data = df.merge(
    branches_df,
    on="branch_id",
    how="left"
)

# Total sales by city
sales_by_city = (
    sales_data
    .groupby("city")["total_amount"]
    .sum()
    .round(2)
    .sort_values(ascending=False)
)

print("\nSales by City:")
print(sales_by_city)





# Total profit by city
profit_by_city = (
    sales_data
    .groupby("city")["profit"]
    .sum()
    .round(2)
    .sort_values(ascending=False)
)

print("\nProfit by City:")
print(profit_by_city)



# Revenue and profit by city
city_summary = (
    sales_data
    .groupby("city")
    .agg(
        total_revenue=("total_amount", "sum"),
        total_profit=("profit", "sum")
    )
    .round(2)
    .sort_values(by="total_revenue", ascending=False)
)

print("\nCity Summary:")
print(city_summary)


city_summary["profit_margin_percent"] = (
    city_summary["total_profit"] / city_summary["total_revenue"] * 100
).round(2)

print("\nCity Summary with Profit Margin:")
print(city_summary)




# Convert sale_date to datetime
sales_data["sale_date"] = pd.to_datetime(sales_data["sale_date"])

# Create month column
sales_data["sales_month"] = sales_data["sale_date"].dt.to_period("M")

# Monthly sales analysis
monthly_sales = (
    sales_data
    .groupby("sales_month")
    .agg(
        total_revenue=("total_amount", "sum"),
        total_profit=("profit", "sum"),
        total_transactions=("sale_id", "count")
    )
    .round(2)
)

print("\nMonthly Sales:")
print(monthly_sales)




# Read products data
cursor.execute("""
    SELECT product_id, product_name, category
    FROM products
""")

products_rows = cursor.fetchall()
products_df = pd.DataFrame(products_rows)

# Connect sales with products
sales_products = sales_data.merge(
    products_df,
    on="product_id",
    how="left"
)

# Top 10 products by revenue
top_products = (
    sales_products
    .groupby(["product_id", "product_name", "category"])
    .agg(
        total_revenue=("total_amount", "sum"),
        total_profit=("profit", "sum"),
        total_quantity=("quantity", "sum")
    )
    .round(2)
    .sort_values(by="total_revenue", ascending=False)
    .head(10)
)

print("\nTop 10 Products:")
print(top_products)

# Sales by product category
sales_by_category = (
    sales_products
    .groupby("category")
    .agg(
        total_revenue=("total_amount", "sum"),
        total_profit=("profit", "sum"),
        total_quantity=("quantity", "sum")
    )
    .round(2)
    .sort_values(by="total_revenue", ascending=False)
)

print("\nSales by Category:")
print(sales_by_category)


# حساب هامش الربح لكل فئة من المنتجات
sales_by_category["profit_margin_percent"] = (
    sales_by_category["total_profit"]
    / sales_by_category["total_revenue"]
    * 100
).round(2)

# عرض النتائج
print("\nSales by Category with Profit Margin:")
print(sales_by_category)

#اغلاق الكود
cursor.close()
connection.close()