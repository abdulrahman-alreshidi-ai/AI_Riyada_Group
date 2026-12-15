# استدعاء مكتبة Dask لمعالجة البيانات الكبيرة
import dask.dataframe as dd


# قراءة بيانات المبيعات باستخدام Dask
sales_df = dd.read_csv(
    r"C:\AI_Riyada_Group_Dataset\sales.csv"
)

# عرض أول 5 صفوف
print(sales_df.head())

# عرض عدد الأجزاء التي قسمت إليها البيانات
print("Partitions:", sales_df.npartitions)





# حساب إجمالي المبيعات
total_sales = sales_df["total_amount"].sum().compute()

# حساب إجمالي الأرباح
total_profit = sales_df["profit"].sum().compute()

# حساب عدد عمليات البيع
total_transactions = sales_df["sale_id"].count().compute()

# عرض مؤشرات الأداء
print("\nBig Data KPIs:")
print("Total Sales:", round(total_sales, 2))
print("Total Profit:", round(total_profit, 2))
print("Total Transactions:", total_transactions)






# تحليل المبيعات حسب الفرع
branch_summary = sales_df.groupby("branch_id").agg({
    "total_amount": "sum",
    "profit": "sum",
    "sale_id": "count"
}).compute()

# تغيير اسم عمود عدد العمليات
branch_summary = branch_summary.rename(
    columns={"sale_id": "transaction_count"}
)

# ترتيب الفروع حسب المبيعات
branch_summary = branch_summary.sort_values(
    "total_amount",
    ascending=False
)

# عرض أفضل 10 فروع
print("\nTop 10 Branches:")
print(branch_summary.head(10))










# تحويل تاريخ البيع إلى نوع تاريخ
sales_df["sale_date"] = dd.to_datetime(
    sales_df["sale_date"],
    errors="coerce"
)

# إنشاء عمود الشهر
sales_df["month"] = sales_df["sale_date"].dt.strftime("%Y-%m")

# تحليل المبيعات والأرباح شهريًا
monthly_summary = sales_df.groupby("month").agg({
    "total_amount": "sum",
    "profit": "sum"
}).compute()

# ترتيب الأشهر
monthly_summary = monthly_summary.sort_index()

# عرض أول الأشهر
print("\nMonthly Sales:")
print(monthly_summary.head(12))






# حفظ تحليل الفروع
branch_summary.to_csv(
    "bigdata_branch_summary.csv",
    index=True
)

# حفظ التحليل الشهري
monthly_summary.to_csv(
    "bigdata_monthly_summary.csv",
    index=True
)

print("\nBig Data analysis completed successfully!")