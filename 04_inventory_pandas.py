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

# قراءة بيانات المخزون
cursor.execute("""
    SELECT *
    FROM inventory
""")

inventory_rows = cursor.fetchall()
inventory_df = pd.DataFrame(inventory_rows)

# قراءة بيانات المنتجات
cursor.execute("""
    SELECT product_id, product_name, category, unit_cost
    FROM products
""")

products_rows = cursor.fetchall()
products_df = pd.DataFrame(products_rows)

# قراءة بيانات الفروع
cursor.execute("""
    SELECT branch_id, branch_name, city
    FROM branches
""")

branches_rows = cursor.fetchall()
branches_df = pd.DataFrame(branches_rows)

# ربط المخزون بالمنتجات
inventory_data = inventory_df.merge(
    products_df,
    on="product_id",
    how="left"
)

# ربط البيانات بالفروع
inventory_data = inventory_data.merge(
    branches_df,
    on="branch_id",
    how="left"
)

# عرض أول 5 صفوف
print("\nFirst 5 Inventory Records:")
print(inventory_data.head())

# عرض عدد الصفوف والأعمدة
print("\nRows:", inventory_data.shape[0])
print("Columns:", inventory_data.shape[1])


# =====================================================
# نظرة عامة على المخزون
# =====================================================

# حساب إجمالي كمية المخزون
total_stock = inventory_data["stock_quantity"].sum()

# حساب متوسط كمية المخزون
average_stock = inventory_data["stock_quantity"].mean()

# حساب أقل وأعلى كمية مخزون
minimum_stock = inventory_data["stock_quantity"].min()
maximum_stock = inventory_data["stock_quantity"].max()

# عرض النتائج
print("\nInventory Overview:")
print("Total Stock:", total_stock)
print("Average Stock:", round(average_stock, 2))
print("Minimum Stock:", minimum_stock)
print("Maximum Stock:", maximum_stock)


# =====================================================
# المنتجات التي تحتاج إعادة طلب
# =====================================================

# اختيار المنتجات التي وصلت إلى مستوى إعادة الطلب أو أقل
low_stock = inventory_data[
    inventory_data["stock_quantity"]
    <= inventory_data["reorder_level"]
]

# ترتيب المنتجات من الأقل مخزوناً
low_stock = low_stock.sort_values(
    by="stock_quantity",
    ascending=True
)

# عرض المنتجات منخفضة المخزون
print("\nLow Stock Products:")
print(
    low_stock[
        [
            "product_name",
            "category",
            "branch_name",
            "city",
            "stock_quantity",
            "reorder_level"
        ]
    ].head(20)
)


# =====================================================
# الفروع التي لديها أكبر عدد من المنتجات منخفضة المخزون
# =====================================================

# حساب عدد المنتجات منخفضة المخزون في كل فرع
low_stock_by_branch = (
    low_stock
    .groupby(["branch_name", "city"])
    .size()
    .sort_values(ascending=False)
)

# عرض النتائج
print("\nLow Stock by Branch:")
print(low_stock_by_branch)


# =====================================================
# حساب قيمة المخزون
# =====================================================

# حساب قيمة كل سجل في المخزون
inventory_data["inventory_value"] = (
    inventory_data["stock_quantity"]
    * inventory_data["unit_cost"]
)

# حساب قيمة المخزون حسب الفرع
inventory_value_by_branch = (
    inventory_data
    .groupby(["branch_name", "city"])
    ["inventory_value"]
    .sum()
    .round(2)
    .sort_values(ascending=False)
)

# عرض قيمة المخزون حسب الفرع
print("\nInventory Value by Branch:")
print(inventory_value_by_branch)


# =====================================================
# قيمة المخزون حسب فئة المنتج
# =====================================================

# حساب كمية وقيمة المخزون لكل فئة
inventory_by_category = (
    inventory_data
    .groupby("category")
    .agg(
        total_stock_quantity=("stock_quantity", "sum"),
        inventory_value=("inventory_value", "sum")
    )
    .round(2)
    .sort_values(
        by="inventory_value",
        ascending=False
    )
)

# عرض النتائج
print("\nInventory by Category:")
print(inventory_by_category)


# =====================================================
# تصنيف حالة المخزون
# =====================================================

# إنشاء عمود حالة المخزون
inventory_data["inventory_status"] = "In Stock"

# تصنيف المنتجات منخفضة المخزون
inventory_data.loc[
    inventory_data["stock_quantity"]
    <= inventory_data["reorder_level"],
    "inventory_status"
] = "Low Stock"

# تصنيف المنتجات التي نفدت
inventory_data.loc[
    inventory_data["stock_quantity"] == 0,
    "inventory_status"
] = "Out of Stock"

# حساب عدد المنتجات في كل حالة
inventory_status = (
    inventory_data
    .groupby("inventory_status")
    .size()
    .sort_values(ascending=False)
)

# عرض حالة المخزون
print("\nInventory Status:")
print(inventory_status)


# إغلاق المؤشر والاتصال
cursor.close()
connection.close()