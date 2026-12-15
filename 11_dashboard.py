
# -*- coding: utf-8 -*-
"""
AI Riyada Group | Dashboard inspired by the exact user-provided reference.

Use with the existing MySQL project and .env:
DB_HOST, DB_USER, DB_PASSWORD, DB_NAME

Put this file in the SAME folder as .env and future_sales_forecast.csv.
Copy riyada_header_skyline.jpg into the same folder (optional hero asset).

Data is LIVE from MySQL: no fabricated KPI/chart numbers.
Investments remain separate from operating revenue.
Map uses precise branch coordinates only when the DB has them;
otherwise clearly labeled approximate city-centre markers.
"""

import base64
import html
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import mysql.connector
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv


# ==========================================
# 01 - إعداد التصميم والبنر
# 01 - Design and Hero
# ==========================================

st.set_page_config(
    page_title="AI Riyada Group",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

# تحميل صورة البنر / Load banner image
hero = ROOT / "riyada_header_skyline.jpg"
hero_css = ""

if hero.is_file():
    hero_css = (
        'background-image:linear-gradient('
        '90deg,rgba(4,20,48,.96) 0%,'
        'rgba(6,32,75,.55) 52%,'
        'rgba(1,15,35,.15) 100%),'
        'url("data:image/jpeg;base64,'
        + base64.b64encode(hero.read_bytes()).decode("ascii")
        + '");'
    )

# تنسيق الواجهة / Interface styling
st.markdown("""
<style>
:root {
    --ink: #082253;
    --blue: #1b67e7;
    --outline: #d9e5f5;
    --paper: #fff;
}

.stApp {
    background: #f2f6fd;
    color: #082253;
}

[data-testid="stAppViewContainer"] {
    background: #f2f6fd;
}

.block-container {
    max-width: 100% !important;
    padding: 0.6rem 1.2rem 2rem 1.2rem !important;
}

header[data-testid="stHeader"] {
    background: transparent;
    height: 2rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #06152f 0%,
        #062047 65%,
        #032453 100%
    );
    min-width: 170px !important;
    max-width: 170px !important;
}

[data-testid="stSidebar"] > div {
    padding-top: .5rem;
}

[data-testid="stSidebar"] * {
    color: #eff6ff;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: .18rem;
}

[data-testid="stSidebar"] label:has(input:checked) {
    background: #1260d9;
    border-radius: 8px;
}

[data-testid="stSidebar"] label {
    padding: 7px 3px;
    border-radius: 8px;
}

[data-testid="stSidebar"] label:hover {
    background: rgba(54,133,246,.24);
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    font-size: 13px;
}

[data-testid="stRadio"] {
    font-size: 13px;
}

[data-testid="stMetric"] {
    padding: 0;
    margin: 0;
}

[data-testid="stHorizontalBlock"] {
    gap: .72rem;
}

[data-testid="stVerticalBlockBorderWrapper"] > div {
    border-radius: 12px !important;
    border-color: #dfe9f7 !important;
    background: #fff !important;
    box-shadow: 0 2px 13px rgba(30,79,137,.06);
}

[data-testid="stVerticalBlockBorderWrapper"]
[data-testid="stPlotlyChart"] {
    margin: 0;
}

h1, h2, h3, h4 {
    color: #0b2250 !important;
    letter-spacing: -.01em;
}

h3 {
    font-size: 1.03rem !important;
}

[data-testid="stSelectbox"] label,
[data-testid="stMultiSelect"] label,
[data-testid="stDateInput"] label {
    font-weight: 650 !important;
    color: #112b55 !important;
    font-size: 12px !important;
}

[data-baseweb="select"] > div {
    border: 1px solid #d9e5f5 !important;
    background: #fff !important;
    min-height: 39px;
}

[data-testid="stButton"] button[kind="primary"] {
    background: linear-gradient(180deg,#3283fa,#105bdd);
    color: white;
    border-radius: 7px;
    border: 0;
}

[data-testid="stButton"] button {
    border-radius: 7px;
}

[data-testid="stDataFrame"] {
    border-radius: 10px;
}

.hero {
    border-radius: 0 0 3px 3px;
    min-height: 112px;
    box-sizing: border-box;
    background: #061832;
    background-size: cover;
    background-position: center;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 28px;
    color: #fff;
    margin: -8px -18px 8px -18px;
    overflow: hidden;
}

.hero h1 {
    font-size: clamp(25px,3vw,43px);
    font-weight: 850;
    color: #fff !important;
    margin: 0 0 3px 0;
}

.hero .subtitle {
    color: #e4ebfb;
    font-size: 11px;
    letter-spacing: 3px;
}

.hero .stamp {
    align-self: flex-start;
    text-align: right;
    font-size: 12px;
    color: #e9f4ff;
    padding-top: 8px;
}

.page-heading {
    display: flex;
    gap: 10px;
    align-items: center;
    margin: 4px 0 8px 0;
}

.page-heading .glyph {
    background: #e8f1ff;
    color: #1866e4;
    font-size: 22px;
    padding: 7px 12px;
    border-radius: 8px;
}

.page-heading .main {
    font-size: 22px;
    font-weight: 850;
    color: #0b2250;
    line-height: 1.1;
}

.page-heading .sub {
    font-size: 12px;
    color: #677a97;
}

.kpi-card {
    border: 1px solid #d5e5fb;
    background: linear-gradient(115deg,#e7f2ff,#f9fcff);
    border-radius: 10px;
    min-height: 94px;
    padding: 12px 10px;
    display: flex;
    gap: 9px;
    align-items: center;
}

.kpi-card.green {
    background: linear-gradient(115deg,#e5f8ed,#fafffc);
    border-color: #cdeedb;
}

.kpi-card.purple {
    background: linear-gradient(115deg,#efe7ff,#fcfaff);
    border-color: #e1d3fd;
}

.kpi-card.orange {
    background: linear-gradient(115deg,#fff1de,#fffdf9);
    border-color: #ffe1b4;
}

.kpi-icon {
    border-radius: 10px;
    padding: 8px 9px;
    min-width: 39px;
    text-align: center;
    font-size: 24px;
    background: #d4e8ff;
    color: #1762cc;
}

.kpi-card.green .kpi-icon {
    background: #ceefdc;
    color: #079251;
}

.kpi-card.purple .kpi-icon {
    background: #e5d3ff;
    color: #752fb8;
}

.kpi-card.orange .kpi-icon {
    background: #ffead0;
    color: #e87812;
}

.kpi-title {
    font-size: 12px;
    color: #143052;
    font-weight: 650;
}

.kpi-number {
    font-size: clamp(17px,1.7vw,25px);
    font-weight: 850;
    color: #092453;
    white-space: nowrap;
    line-height: 1.3;
}

.kpi-foot {
    font-size: 10px;
    color: #6b7d99;
    margin-top: 2px;
}

.section-heading {
    font-weight: 800;
    font-size: 15px;
    color: #092453;
    margin: 0 0 2px 0;
}

.note {
    font-size: 11px;
    color: #6b7d95;
}

.brand {
    text-align: center;
    color: white;
    line-height: 1.12;
    padding: 3px 0 22px;
}

.brand svg {
    width: 65px;
    height: 45px;
}

.brand strong {
    font-size: 16px;
    color: #fff !important;
}
</style>
""", unsafe_allow_html=True)




# ==========================================
# 02 - نظام تبديل اللغة
# 02 - Working Language Switch
# ==========================================

# قراءة اللغة من الرابط
# Read language from URL
try:
    requested_lang = st.query_params.get("lang", "en")
except AttributeError:
    requested_lang = st.experimental_get_query_params().get(
        "lang", ["en"]
    )[-1]

if isinstance(requested_lang, list):
    requested_lang = requested_lang[-1] if requested_lang else "en"

if requested_lang not in ("ar", "en"):
    requested_lang = "en"

AR = requested_lang == "ar"


# زر قابل للضغط من الدائرة والكلمة
# Make the entire circle and label clickable
def language_link(code, label):

    active = requested_lang == code

    background = "#ff4e57" if active else "#ffffff"
    border = "#ff4e57" if active else "#b7c7dc"

    inner_dot = (
        '<span style="display:block;width:6px;height:6px;'
        'border-radius:50%;background:white;"></span>'
        if active else ""
    )

    return (
        f'<a href="?lang={code}" target="_self" '
        'style="display:inline-flex;align-items:center;'
        'gap:8px;padding:9px 8px;'
        'color:#102d54;text-decoration:none;'
        'font-size:13px;font-weight:600;'
        'cursor:pointer;position:relative;z-index:10;">'
        '<span style="display:inline-flex;'
        'align-items:center;justify-content:center;'
        'width:19px;height:19px;flex-shrink:0;'
        f'background:{background};'
        f'border:1px solid {border};'
        'border-radius:50%;'
        'pointer-events:none;">'
        f'{inner_dot}'
        '</span>'
        f'<span style="pointer-events:none;">{label}</span>'
        '</a>'
    )


# عرض خيارَي اللغة مرة واحدة فقط
# Display one language selector
language_html = (
    '<div dir="ltr" style="display:flex;'
    'align-items:center;justify-content:flex-start;'
    'gap:12px;width:max-content;">'
    + language_link("en", "English")
    + language_link("ar", "العربية")
    + '</div>'
)

st.markdown(
    language_html,
    unsafe_allow_html=True
)


# دالة الترجمة
# Translation helper
def t(ar, en):
    return ar if AR else en

# ==========================================
# 02.1 - ترجمة المدن والقطاعات
# 02.1 - City and Sector Translations
# ==========================================

CITY_NAMES_AR = {
    "Riyadh": "الرياض",
    "Jeddah": "جدة",
    "Dammam": "الدمام",
    "Madinah": "المدينة المنورة",
    "Makkah": "مكة المكرمة",
    "Mecca": "مكة المكرمة",
    "Khobar": "الخبر",
    "Taif": "الطائف"
}

SECTOR_NAMES_AR = {
    "Fuel Stations": "محطات الوقود",
    "Supermarkets": "السوبرماركت",
    "Hotels": "الفنادق",
    "Healthcare": "الرعاية الصحية",
    "Heavy Transportation": "النقل الثقيل",
    "Investments": "الاستثمارات"
}


def city_label(value):
    value = str(value)

    return (
        CITY_NAMES_AR.get(value, value)
        if AR else value
    )


def sector_label(value):
    value = str(value)

    return (
        SECTOR_NAMES_AR.get(value, value)
        if AR else value
    )


# ==========================================
# 02.2 - ترجمة أعمدة الجداول
# 02.2 - Table Column Translations
# ==========================================

COLUMN_LABELS_AR = {
    "activity_date": "التاريخ",
    "record_id": "رقم العملية",
    "branch_id": "رقم الفرع",
    "city": "المدينة",
    "sector_id": "رقم القطاع",
    "sector_name": "القطاع",
    "customer_id": "رقم العميل",
    "revenue": "الإيرادات (ريال)",
    "profit": "الأرباح (ريال)",
    "source": "مصدر العملية",
    "invested_amount": "المبلغ المستثمر",
    "current_value": "القيمة الحالية",
    "profit_loss": "الربح أو الخسارة",
    "activity_count": "عدد العمليات",
    "first_day": "أول تاريخ",
    "last_day": "آخر تاريخ"
}


def display_table(frame):
    out = frame.copy()

    if not AR:
        return out

    if "city" in out.columns:
        out["city"] = out["city"].map(city_label)

    if "sector_name" in out.columns:
        out["sector_name"] = out[
            "sector_name"
        ].map(sector_label)

    if "source" in out.columns:
        out["source"] = out["source"].replace({
            "Sales": "مبيعات",
            "Hotels": "فنادق",
            "Healthcare": "رعاية صحية",
            "Transport": "نقل"
        })

    return out.rename(columns=COLUMN_LABELS_AR)


# ==========================================
# 02.3 - أسماء صفحات القائمة الجانبية
# 02.3 - Sidebar Page Labels
# ==========================================

page_labels = {
    "Dashboard": t("لوحة التحكم", "Dashboard"),
    "Sales": t("المبيعات", "Sales"),
    "Customers": t("العملاء", "Customers"),
    "Branches": t("الفروع", "Branches"),
    "Sectors": t("القطاعات", "Sectors"),
    "Forecast": t("التنبؤ", "Forecast"),
    "Map": t("الخريطة", "Map"),
    "Reports": t("التقارير", "Reports")
}

nav_options = list(page_labels.keys())


# ==========================================
# 02.4 - القائمة الجانبية
# 02.4 - Sidebar Navigation
# ==========================================

with st.sidebar:

    # شعار المجموعة
    # Group logo
    logo_html = (
        '<div class="brand">'
        '<svg viewBox="0 0 75 48" fill="none" '
        'xmlns="http://www.w3.org/2000/svg">'
        '<path d="M5 37 L24 17 L33 25 L43 8 L70 37" '
        'stroke="#2C7DCE" stroke-width="5"/>'
        '<path d="M17 37 L35 18 L57 37" '
        'stroke="#1D5EA4" stroke-width="4"/>'
        '</svg>'
        '<br>'
        '<strong>AI Riyada<br>Group</strong>'
        '</div>'
    )

    st.markdown(
        logo_html,
        unsafe_allow_html=True
    )

    # قائمة التنقل
    # Navigation menu
    page = st.radio(
        t("الصفحات", "Pages"),
        options=nav_options,
        format_func=lambda p: page_labels[p],
        label_visibility="collapsed",
        key="navigation_page"
    )

    st.markdown(
        '<div style="margin-top:45px;'
        'font-size:10px;'
        'color:#83a5cf;'
        'text-align:center;">'
        'AI Riyada Group<br>'
        'Business Intelligence'
        '</div>',
        unsafe_allow_html=True
    )


# ==========================================
# 02.5 - التاريخ والوقت
# 02.5 - Date and Time
# ==========================================

now = datetime.now(
    timezone(timedelta(hours=3))
)

if AR:
    month_names_ar = (
        "يناير",
        "فبراير",
        "مارس",
        "أبريل",
        "مايو",
        "يونيو",
        "يوليو",
        "أغسطس",
        "سبتمبر",
        "أكتوبر",
        "نوفمبر",
        "ديسمبر"
    )

    stamp = (
        f"{now.day:02d} "
        f"{month_names_ar[now.month - 1]} "
        f"{now.year}<br>"
        + now.strftime("%I:%M")
        + (" ص" if now.hour < 12 else " م")
    )
else:
    stamp = (
        now.strftime("%d %b %Y")
        + "<br>"
        + now.strftime("%I:%M %p")
    )


# ==========================================
# 02.6 - البنر العلوي
# 02.6 - Dashboard Header Banner
# ==========================================

# عرض البنر مرة واحدة
# Display the banner once
banner_html = (
    f'<div class="hero" style="{hero_css}">'
    '<div>'
    '<h1>AI Riyada Group</h1>'
    f'<div class="subtitle">'
    f'{t("أعمال ذكية • بيانات • تحليلات", "INTELLIGENT BUSINESS • DATA • ANALYTICS")}'
    '</div>'
    '</div>'
    f'<div class="stamp">▦&nbsp; {stamp}</div>'
    '</div>'
)

st.markdown(
    banner_html,
    unsafe_allow_html=True
)


# ==========================================
# 02.7 - عنوان الصفحة
# 02.7 - Dashboard Page Heading
# ==========================================

page_title = (
    t(
        "لوحة التحكم التنفيذية",
        "Executive Dashboard"
    )
    if page == "Dashboard"
    else page_labels[page]
)

page_subtitle = t(
    "ملخص الأداء وبيانات مجموعة الريادة",
    "Key insights and performance overview for AI Riyada Group"
)

direction = "rtl" if AR else "ltr"

heading_html = (
    f'<div class="page-heading" dir="{direction}">'
    '<span class="glyph">▥</span>'
    '<div>'
    f'<div class="main">{html.escape(page_title)}</div>'
    f'<div class="sub">{html.escape(page_subtitle)}</div>'
    '</div>'
    '</div>'
)

st.markdown(
    heading_html,
    unsafe_allow_html=True
)

# ==========================================
# 03 - الوصول إلى MySQL والتخزين المؤقت
# 03 - MySQL Data Access and Cache
# ==========================================

@st.cache_data(ttl=90, show_spinner=False)
def sql_df(query, params=()):

    db = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    try:
        cur = db.cursor()

        try:
            cur.execute(
                query,
                tuple(params)
            )

            columns = [
                c[0]
                for c in cur.description
            ]

            return pd.DataFrame(
                cur.fetchall(),
                columns=columns
            )

        finally:
            cur.close()

    finally:
        db.close()


# قراءة بيانات القطاعات والفروع ونطاق التواريخ
# Load sectors, branches and date limits
try:

    sectors = sql_df(
        "SELECT sector_id, sector_name "
        "FROM sectors ORDER BY sector_id"
    )

    branches = sql_df("""
        SELECT
            b.branch_id,
            b.city,
            b.sector_id,
            s.sector_name
        FROM branches b
        JOIN sectors s
            ON b.sector_id = s.sector_id
        ORDER BY
            b.city,
            b.sector_id,
            b.branch_id
    """)

    limits = sql_df("""
        SELECT
            MIN(d) AS first_day,
            MAX(d) AS last_day
        FROM (
            SELECT MIN(DATE(sale_date)) AS d
            FROM sales

            UNION ALL

            SELECT MAX(DATE(sale_date))
            FROM sales

            UNION ALL

            SELECT MIN(check_in)
            FROM hotel_bookings

            UNION ALL

            SELECT MAX(check_in)
            FROM hotel_bookings

            UNION ALL

            SELECT MIN(visit_date)
            FROM healthcare_visits

            UNION ALL

            SELECT MAX(visit_date)
            FROM healthcare_visits

            UNION ALL

            SELECT MIN(trip_date)
            FROM transport_trips

            UNION ALL

            SELECT MAX(trip_date)
            FROM transport_trips
        ) q
    """)

except mysql.connector.Error as exc:

    st.error(
        t(
            "تعذر الاتصال بقاعدة MySQL: ",
            "Could not connect to MySQL: "
        ) + str(exc)
    )

    st.stop()


if sectors.empty or branches.empty:

    st.warning(
        t(
            "قاعدة البيانات لا تحتوي قطاعات وفروعًا.",
            "Missing sectors or branches in the database."
        )
    )

    st.stop()


sector_names = {
    int(r.sector_id): str(r.sector_name)
    for r in sectors.itertuples()
}

city_options = sorted(
    branches.city.dropna().unique().tolist()
)

first_day = limits.iloc[0].first_day
last_day = limits.iloc[0].last_day

min_date = (
    first_day
    if pd.notna(first_day)
    else date.today()
)

max_date = (
    last_day
    if pd.notna(last_day)
    else date.today()
)

if isinstance(min_date, pd.Timestamp):
    min_date = min_date.date()

if isinstance(max_date, pd.Timestamp):
    max_date = max_date.date()


# ==========================================
# 04 - فلاتر لوحة التحكم
# 04 - Dashboard Filters
# ==========================================

# مسح اختيار الفروع عند تغيير المدينة أو القطاع
# Clear branches when cities or sectors change
def clear_branch_selection():
    st.session_state["flt_branches"] = []


# إعادة ضبط الفلاتر
# Reset all filters
def reset_filters():

    for key in (
        "flt_sectors",
        "flt_cities",
        "flt_branches"
    ):
        st.session_state[key] = []

    st.session_state["flt_dates"] = (
        min_date,
        max_date
    )


with st.container(border=True):

    cols = st.columns(
        [1.1, 1.1, 1.1, 1.24, .75, .55],
        vertical_alignment="bottom"
    )

    # اختيار القطاعات
    # Sector selection
    with cols[0]:

        selected_sectors = st.multiselect(
            t("القطاعات", "Sector ID"),
            sectors.sector_id.tolist(),
            format_func=lambda key: sector_label(
                sector_names[int(key)]
            ),
            placeholder=t(
                "كل القطاعات",
                "All Sectors"
            ),
            key="flt_sectors",
            on_change=clear_branch_selection
        )

    # اختيار المدن
    # City selection
    with cols[2]:

        selected_cities = st.multiselect(
            t("المدن", "City"),
            city_options,
            format_func=city_label,
            placeholder=t(
                "كل المدن",
                "All Cities"
            ),
            key="flt_cities",
            on_change=clear_branch_selection
        )

    available_branches = branches.copy()

    if selected_cities:
        available_branches = available_branches[
            available_branches.city.isin(
                selected_cities
            )
        ]

    if selected_sectors:
        available_branches = available_branches[
            available_branches.sector_id.isin(
                selected_sectors
            )
        ]

    labels = {
        int(r.branch_id): (
            f"{r.branch_id} - "
            f"{city_label(r.city)} - "
            f"{sector_label(r.sector_name)}"
        )
        for r in available_branches.itertuples()
    }

    # اختيار الفروع
    # Branch selection
    with cols[1]:

        selected_branches = st.multiselect(
            t("الفروع", "Branch ID"),
            available_branches.branch_id.tolist(),
            format_func=lambda key: labels[int(key)],
            placeholder=t(
                "كل الفروع",
                "All Branches"
            ),
            key="flt_branches"
        )

    # نطاق التاريخ
    # Date range
    with cols[3]:

        dr = st.date_input(
            t("تاريخ العمليات", "Sales Date Range"),
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            key="flt_dates"
        )

    # تطبيق الفلاتر
    # Apply filters
    with cols[4]:

        if st.button(
            t("تطبيق الفلاتر", "Apply Filters"),
            type="primary",
            use_container_width=True
        ):
            sql_df.clear()
            st.rerun()

    # إعادة الضبط
    # Reset button
    with cols[5]:

        st.button(
            t("إعادة ضبط", "Reset"),
            on_click=reset_filters,
            use_container_width=True
        )


if not isinstance(dr, (tuple, list)) or len(dr) != 2:

    st.info(
        t(
            "حدد تاريخ البداية والنهاية.",
            "Choose both start and end dates."
        )
    )

    st.stop()


start_date, end_date = dr

if start_date > end_date:
    start_date, end_date = end_date, start_date


# ==========================================
# 05 - بيانات القطاعات التشغيلية الحية
# 05 - Live Operating Sector Data
# ==========================================

OPERATING_SQL = """
SELECT
    s.branch_id,
    DATE(s.sale_date) AS activity_date,
    s.total_amount AS revenue,
    s.profit,
    'Sales' AS source
FROM sales s
JOIN branches b
    ON b.branch_id = s.branch_id
WHERE b.sector_id IN (1,2)

UNION ALL

SELECT
    h.branch_id,
    h.check_in,
    h.revenue,
    h.profit,
    'Hotels'
FROM hotel_bookings h
JOIN branches b
    ON b.branch_id = h.branch_id
WHERE b.sector_id = 3

UNION ALL

SELECT
    v.branch_id,
    v.visit_date,
    v.revenue,
    v.profit,
    'Healthcare'
FROM healthcare_visits v
JOIN branches b
    ON b.branch_id = v.branch_id
WHERE b.sector_id = 4

UNION ALL

SELECT
    tr.branch_id,
    tr.trip_date,
    tr.revenue,
    tr.profit,
    'Transport'
FROM transport_trips tr
JOIN branches b
    ON b.branch_id = tr.branch_id
WHERE b.sector_id = 5
"""


# إنشاء شروط IN لاستعلامات SQL
# Build SQL IN clauses
def add_in(parts, params, col, values):

    if values:

        parts.append(
            f"{col} IN ("
            + ",".join(["%s"] * len(values))
            + ")"
        )

        params.extend([
            int(x)
            if col.endswith(
                ("sector_id", "branch_id")
            )
            else x
            for x in values
        ])


clauses = [
    "x.activity_date >= %s",
    "x.activity_date < %s"
]

param = [
    start_date,
    end_date + timedelta(days=1)
]

add_in(
    clauses,
    param,
    "b.city",
    selected_cities
)

add_in(
    clauses,
    param,
    "b.sector_id",
    selected_sectors
)

add_in(
    clauses,
    param,
    "b.branch_id",
    selected_branches
)

where = " AND ".join(clauses)


try:

    # حساب بيانات الأنشطة التشغيلية
    # Aggregate operating activities
    activity = sql_df(
        f"""
        SELECT
            x.activity_date,
            x.source,
            b.branch_id,
            b.city,
            b.sector_id,
            sec.sector_name,
            SUM(x.revenue) AS revenue,
            SUM(x.profit) AS profit,
            COUNT(*) AS activity_count

        FROM ({OPERATING_SQL}) x

        JOIN branches b
            ON b.branch_id = x.branch_id

        JOIN sectors sec
            ON sec.sector_id = b.sector_id

        WHERE {where}

        GROUP BY
            x.activity_date,
            x.source,
            b.branch_id,
            b.city,
            b.sector_id,
            sec.sector_name

        ORDER BY x.activity_date
        """,
        param
    )

    # الاستثمارات منفصلة عن التشغيل
    # Investments are separate from operating revenue
    inv_parts = [
        "i.trade_date >= %s",
        "i.trade_date < %s",
        "b.sector_id=6"
    ]

    inv_param = [
        start_date,
        end_date + timedelta(days=1)
    ]

    add_in(
        inv_parts,
        inv_param,
        "b.city",
        selected_cities
    )

    add_in(
        inv_parts,
        inv_param,
        "b.sector_id",
        selected_sectors
    )

    add_in(
        inv_parts,
        inv_param,
        "b.branch_id",
        selected_branches
    )

    investments = sql_df(
        """
        SELECT
            b.city,
            b.branch_id,
            SUM(i.invested_amount) AS invested_amount,
            SUM(i.current_value) AS current_value,
            SUM(i.profit_loss) AS profit_loss,
            COUNT(*) AS activity_count

        FROM investments i

        JOIN branches b
            ON b.branch_id = i.branch_id

        WHERE
        """
        + " AND ".join(inv_parts)
        + " GROUP BY b.city,b.branch_id",
        inv_param
    )

    customer_count = int(
        sql_df(
            "SELECT COUNT(*) AS n FROM customers"
        ).iloc[0].n
    )

except mysql.connector.Error as exc:

    st.error(
        t(
            "خطأ في استعلام قاعدة البيانات: ",
            "Database query error: "
        ) + str(exc)
    )

    st.stop()


# تحويل القيم الرقمية
# Convert numeric values
for df, number_cols in [
    (
        activity,
        ["revenue", "profit", "activity_count"]
    ),
    (
        investments,
        [
            "invested_amount",
            "current_value",
            "profit_loss",
            "activity_count"
        ]
    )
]:

    for col in number_cols:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        ).fillna(0)


if not activity.empty:

    activity["activity_date"] = pd.to_datetime(
        activity.activity_date,
        errors="coerce"
    )


total_revenue = float(activity.revenue.sum())
total_profit = float(activity.profit.sum())
total_records = int(activity.activity_count.sum())


# ==========================================
# 06 - دوال الرسوم البيانية
# 06 - Chart Helpers
# ==========================================

CHART_FONT = "#1b345f"
CHART_GRID = "#e6eef9"

CONFIG = {
    "displayModeBar": False,
    "responsive": True
}


def theme(fig, height=235, legend=False):

    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=5, r=12, t=8, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            size=11,
            color=CHART_FONT
        ),
        showlegend=legend
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor=CHART_GRID,
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor=CHART_GRID,
        zeroline=False
    )

    return fig


def chart_box(label):

    st.markdown(
        f'<div class="section-heading">'
        f'{html.escape(label)}'
        f'</div>',
        unsafe_allow_html=True
    )


# رسم إيرادات المدن
# City revenue chart
def city_chart():

    if activity.empty:

        st.info(
            t(
                "لا توجد بيانات لهذه الفلاتر",
                "No data for these filters"
            )
        )

        return

    df = activity.groupby(
        "city",
        as_index=False
    ).revenue.sum().sort_values("revenue")

    if df.empty:
        return

    df["city_display"] = df["city"].map(
        city_label
    )

    hi = float(df.revenue.max())
    lo = float(df.revenue.min())

    fig = px.bar(
        df,
        x="revenue",
        y="city_display",
        orientation="h",
        color="revenue",
        text="revenue",
        color_continuous_scale=[
            "#93d4fa",
            "#398ff7",
            "#1661e5"
        ],
        range_color=(
            lo,
            hi if hi > lo else lo + 1
        )
    )

    fig.update_traces(
        texttemplate="%{text:,.0f}",
        textposition="outside",
        cliponaxis=False
    )

    theme(fig, 222)

    fig.update_layout(
        coloraxis_showscale=False,
        margin=dict(l=3, r=70, t=5, b=30)
    )

    fig.update_xaxes(
        title="SAR",
        tickformat="~s"
    )

    fig.update_yaxes(
        title=None,
        automargin=True
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CONFIG
    )


# رسم الاتجاه الشهري
# Monthly trend chart
def monthly_chart():

    if activity.empty:
        st.info(
            t(
                "لا توجد بيانات شهرية",
                "No monthly data"
            )
        )
        return

    z = activity.copy()

    z["month"] = (
        z.activity_date
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    z = z.groupby(
        "month",
        as_index=False
    ).revenue.sum()

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=z.month,
            y=z.revenue,
            mode="lines+markers",
            name=t("الإيرادات", "Revenue"),
            line=dict(
                color="#2078f4",
                width=2.5
            ),
            marker=dict(size=5),
            fill="tozeroy",
            fillcolor="rgba(32,120,244,.12)"
        )
    )

    theme(fig, 222)

    fig.update_layout(
        margin=dict(l=2, r=5, t=5, b=28)
    )

    fig.update_xaxes(
        title=None,
        tickformat="%b %Y"
    )

    fig.update_yaxes(
        title="SAR",
        tickformat="~s",
        rangemode="tozero"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CONFIG
    )


# رسم الإيرادات والأرباح حسب القطاع
# Revenue and profit by sector
def sector_chart():

    if activity.empty:

        st.info(
            t(
                "لا توجد بيانات قطاعية",
                "No sector data"
            )
        )

        return

    z = activity.groupby(
        "sector_name",
        as_index=False
    )[["revenue", "profit"]].sum()

    z["sector_display"] = z[
        "sector_name"
    ].map(sector_label)

    m = z.melt(
        id_vars="sector_display",
        value_vars=["revenue", "profit"],
        var_name="Metric",
        value_name="Amount"
    )

    m["Metric"] = m["Metric"].map({
        "revenue": t("الإيرادات", "Sales"),
        "profit": t("الأرباح", "Profit")
    })

    fig = px.bar(
        m,
        x="sector_display",
        y="Amount",
        color="Metric",
        barmode="group",
        color_discrete_map={
            t("الإيرادات", "Sales"): "#2678f2",
            t("الأرباح", "Profit"): "#2dab68"
        }
    )

    theme(
        fig,
        222,
        legend=True
    )

    fig.update_layout(
        legend=dict(
            orientation="h",
            y=1.23,
            x=.53,
            title=None
        ),
        margin=dict(
            l=2,
            r=6,
            t=13,
            b=36
        )
    )

    fig.update_xaxes(
        title=None,
        tickangle=-15
    )

    fig.update_yaxes(
        title="SAR",
        tickformat="~s"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CONFIG
    )


# رسم توزيع المبيعات
# Sales distribution chart
def donut_chart():

    if activity.empty:

        st.info(
            t(
                "لا توجد بيانات توزيع",
                "No distribution data"
            )
        )

        return

    z = activity.groupby(
        "city",
        as_index=False
    ).revenue.sum()

    z["city_display"] = z[
        "city"
    ].map(city_label)

    fig = px.pie(
        z,
        values="revenue",
        names="city_display",
        hole=.65,
        color_discrete_sequence=[
            "#2479f4",
            "#2db06b",
            "#ffa42a",
            "#8c49d8",
            "#f04d56",
            "#7ca1ca"
        ]
    )

    theme(
        fig,
        220,
        legend=True
    )

    fig.update_traces(
        textinfo="none",
        hovertemplate=(
            "%{label}<br>"
            "%{value:,.2f}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        margin=dict(
            l=0,
            r=0,
            t=8,
            b=7
        ),
        legend=dict(
            orientation="v",
            x=1.03,
            y=.91,
            font=dict(size=10)
        ),
        annotations=[
            dict(
                text=(
                    f"{z.revenue.sum() / 1e6:.2f}M"
                    "<br>"
                    "<span style='font-size:10px'>SAR</span>"
                ),
                x=.36,
                y=.5,
                showarrow=False,
                font=dict(
                    size=17,
                    color="#092453"
                )
            )
        ]
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CONFIG
    )


# رسم توقعات المبيعات
# Sales forecast chart
def forecast_chart():

    path = ROOT / "future_sales_forecast.csv"

    if not path.is_file():

        st.info(
            t(
                "ملف توقعات المبيعات غير موجود",
                "Forecast CSV not found"
            )
        )

        return

    if (
        selected_cities
        or selected_branches
        or selected_sectors
        or start_date != min_date
        or end_date != max_date
    ):

        st.info(
            t(
                "امسح الفلاتر لعرض توقعات نموذج المبيعات العام.",
                "Clear filters to see the total-sales forecast."
            )
        )

        return

    forecast = pd.read_csv(path)

    if not {
        "date",
        "predicted_sales"
    }.issubset(forecast.columns):

        st.warning(
            t(
                "يجب أن يحتوي ملف التنبؤ على date و predicted_sales",
                "Forecast CSV requires date, predicted_sales"
            )
        )

        return

    forecast["date"] = pd.to_datetime(
        forecast.date,
        errors="coerce"
    )

    forecast["predicted_sales"] = pd.to_numeric(
        forecast.predicted_sales,
        errors="coerce"
    )

    forecast = forecast.dropna(
        subset=["date", "predicted_sales"]
    ).sort_values("date")

    if forecast.empty or activity.empty:

        st.info(
            t(
                "بيانات التنبؤ غير مكتملة",
                "Forecast data incomplete"
            )
        )

        return

    actual = activity[
        activity.source == "Sales"
    ].groupby(
        "activity_date",
        as_index=False
    ).revenue.sum().tail(60)

    if actual.empty:

        st.info(
            t(
                "لا توجد بيانات فعلية",
                "No actual sales data"
            )
        )

        return

    fig = go.Figure()

    fig.add_scatter(
        x=actual.activity_date,
        y=actual.revenue,
        mode="lines",
        name=t(
            "المبيعات الفعلية",
            "Actual Sales"
        ),
        line=dict(
            color="#1680fb",
            width=2
        )
    )

    fig.add_scatter(
        x=forecast.date,
        y=forecast.predicted_sales,
        mode="lines",
        name=t(
            "المبيعات المتوقعة",
            "Forecast (Predicted)"
        ),
        line=dict(
            color="#fb7441",
            width=2,
            dash="dash"
        )
    )

    theme(
        fig,
        218,
        legend=True
    )

    fig.update_layout(
        legend=dict(
            orientation="h",
            x=.08,
            y=1.22,
            font=dict(size=10)
        ),
        margin=dict(
            l=0,
            r=0,
            t=10,
            b=25
        )
    )

    fig.update_xaxes(title=None)

    fig.update_yaxes(
        title=t(
            "المبيعات اليومية (ريال)",
            "Daily Sales (SAR)"
        ),
        tickformat="~s"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config=CONFIG
    )


# ==========================================
# 07 - خريطة الفروع
# 07 - Branch Map
# ==========================================

# إحداثيات تقريبية لمراكز المدن
# Approximate city-centre coordinates
CITY_COORDS = {
    "Riyadh": (24.7136, 46.6753),
    "Jeddah": (21.4858, 39.1925),
    "Dammam": (26.4207, 50.0888),
    "Madinah": (24.5247, 39.5692),
    "Makkah": (21.3891, 39.8579),
    "Mecca": (21.3891, 39.8579)
}


def map_chart():

    display_branches = available_branches.copy()

    if selected_branches:

        display_branches = display_branches[
            display_branches.branch_id.isin(
                selected_branches
            )
        ]

    if display_branches.empty:

        st.info(
            t(
                "لا توجد فروع",
                "No branches"
            )
        )

        return

    try:
        import pydeck as pdk

    except ImportError:

        st.warning(
            t(
                "مكتبة الخرائط غير مثبتة: pip install pydeck",
                "Install pydeck: pip install pydeck"
            )
        )

        return

    # فحص وجود إحداثيات دقيقة
    # Check actual branch coordinates
    cols = sql_df("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = DATABASE()
          AND table_name = 'branches'
    """).iloc[:, 0].astype(str).str.lower().tolist()

    latcol = next(
        (
            x for x in ("latitude", "lat")
            if x in cols
        ),
        None
    )

    loncol = next(
        (
            x for x in ("longitude", "lng", "lon")
            if x in cols
        ),
        None
    )

    precise = bool(latcol and loncol)

    if precise:

        geo = sql_df(
            f"""
            SELECT
                branch_id,
                {latcol} AS lat,
                {loncol} AS lon
            FROM branches
            """
        )

        geo["lat"] = pd.to_numeric(
            geo.lat,
            errors="coerce"
        )

        geo["lon"] = pd.to_numeric(
            geo.lon,
            errors="coerce"
        )

        pts = display_branches.merge(
            geo,
            on="branch_id",
            how="left"
        ).dropna(
            subset=["lat", "lon"]
        )

    else:

        # عند غياب الإحداثيات نعرض مراكز المدن تقريبًا
        # Use approximate city centres if exact coordinates are missing
        pts = display_branches[
            ["city"]
        ].drop_duplicates().copy()

        pts["lat"] = pts.city.map(
            lambda c: CITY_COORDS.get(
                c,
                (None, None)
            )[0]
        )

        pts["lon"] = pts.city.map(
            lambda c: CITY_COORDS.get(
                c,
                (None, None)
            )[1]
        )

        pts = pts.dropna(
            subset=["lat", "lon"]
        )

        pts["branch_id"] = "—"

        pts["sector_name"] = t(
            "مركز المدينة التقريبي",
            "Approximate city centre"
        )

    if pts.empty:

        st.info(
            t(
                "لا توجد إحداثيات متاحة",
                "No coordinates available"
            )
        )

        return

    pts = pts.copy()

    pts["lat"] = pts.lat.astype(float)
    pts["lon"] = pts.lon.astype(float)

    sales_by_city = (
        activity.groupby(
            "city",
            as_index=False
        ).revenue.sum()
        if not activity.empty
        else pd.DataFrame(
            columns=["city", "revenue"]
        )
    )

    pts = pts.merge(
        sales_by_city,
        on="city",
        how="left"
    )

    pts["revenue"] = pts.revenue.fillna(0)

    low = float(pts.revenue.min())
    high = float(pts.revenue.max())

    # ألوان النقاط بحسب إيرادات المدن
    # Map marker colors based on city revenue
    def get_color(x):

        ratio = (
            (x - low) / (high - low)
            if high > low
            else .5
        )

        if ratio > .67:
            return [39, 115, 241, 205]

        if ratio > .33:
            return [35, 174, 106, 210]

        return [241, 127, 58, 210]

    pts["fill_color"] = pts.revenue.apply(
        get_color
    )

    pts["display_city"] = pts[
        "city"
    ].map(city_label)

    pts["display_sector"] = pts[
        "sector_name"
    ].map(sector_label)

    view = pdk.ViewState(
        latitude=float(pts.lat.mean()),
        longitude=float(pts.lon.mean()),
        zoom=(
            9
            if pts.city.nunique() == 1
            else 4.3
        ),
        pitch=42,
        bearing=0
    )

    layer = pdk.Layer(
        "ScatterplotLayer",
        data=pts,
        get_position="[lon,lat]",
        get_fill_color="fill_color",
        get_radius=(
            12000
            if len(pts) > 1
            else 4000
        ),
        radius_min_pixels=8,
        radius_max_pixels=20,
        pickable=True,
        stroked=True,
        get_line_color=[255, 255, 255],
        line_width_min_pixels=1.5
    )

    deck = pdk.Deck(
        layers=[layer],
        initial_view_state=view,
        map_style=(
            "https://basemaps.cartocdn.com/"
            "gl/dark-matter-gl-style/style.json"
        ),
        tooltip={
            "html": (
                "<b>{display_city}</b><br/>"
                "{display_sector}<br/>"
                + t(
                    "إيرادات المدينة",
                    "City revenue"
                )
                + ": {revenue}"
            ),
            "style": {
                "backgroundColor": "#071833",
                "color": "white"
            }
        }
    )

    st.pydeck_chart(
        deck,
        use_container_width=True,
        height=235
    )

    if not precise:

        st.caption(
            t(
                "النقاط تمثل مراكز المدن تقريبًا، "
                "وليست عناوين الفروع. "
                "نحتاج إحداثيات الفروع لعرضها بدقة.",
                "City-centre markers only, not actual "
                "branch locations. Exact branch "
                "coordinates are required."
            )
        )


# ==========================================
# 07.1 - أحدث العمليات
# 07.1 - Recent Transactions
# ==========================================

def export_recent():

    # قراءة أعمدة جدول المبيعات الفعلية
    # Read actual sales table columns
    sale_cols = set(
        sql_df("""
            SELECT COLUMN_NAME
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'sales'
        """).iloc[:, 0]
        .astype(str)
        .str.lower()
        .tolist()
    )

    id_field = next(
        (
            v for v in (
                "sale_id",
                "transaction_id",
                "id"
            )
            if v in sale_cols
        ),
        None
    )

    customer_field = (
        "s.customer_id"
        if "customer_id" in sale_cols
        else "NULL"
    )

    sales_id = (
        f"CAST(s.{id_field} AS CHAR)"
        if id_field
        else "NULL"
    )

    # دمج العمليات مع تسمية الأعمدة
    # Combine transactions with explicit SQL aliases
    records_sql = f"""
    SELECT
        x.activity_date,
        x.record_id,
        x.branch_id,
        b.city,
        sec.sector_name,
        x.customer_id,
        x.revenue,
        x.profit,
        x.source

    FROM (
        SELECT
            DATE(s.sale_date) AS activity_date,
            {sales_id} AS record_id,
            s.branch_id AS branch_id,
            {customer_field} AS customer_id,
            s.total_amount AS revenue,
            s.profit AS profit,
            'Sales' AS source
        FROM sales s

        UNION ALL

        SELECT
            h.check_in,
            CAST(h.booking_id AS CHAR),
            h.branch_id,
            h.customer_id,
            h.revenue,
            h.profit,
            'Hotels'
        FROM hotel_bookings h

        UNION ALL

        SELECT
            v.visit_date,
            CAST(v.visit_id AS CHAR),
            v.branch_id,
            v.customer_id,
            v.revenue,
            v.profit,
            'Healthcare'
        FROM healthcare_visits v

        UNION ALL

        SELECT
            tr.trip_date,
            CAST(tr.trip_id AS CHAR),
            tr.branch_id,
            NULL,
            tr.revenue,
            tr.profit,
            'Transport'
        FROM transport_trips tr
    ) x

    JOIN branches b
        ON b.branch_id = x.branch_id

    JOIN sectors sec
        ON sec.sector_id = b.sector_id

    WHERE x.activity_date >= %s
      AND x.activity_date < %s
    """

    p = [
        start_date,
        end_date + timedelta(days=1)
    ]

    filters = []

    add_in(
        filters,
        p,
        "b.city",
        selected_cities
    )

    add_in(
        filters,
        p,
        "b.sector_id",
        selected_sectors
    )

    add_in(
        filters,
        p,
        "b.branch_id",
        selected_branches
    )

    if filters:
        records_sql += (
            " AND "
            + " AND ".join(filters)
        )

    records_sql += """
        ORDER BY
            x.activity_date DESC,
            x.record_id DESC
        LIMIT 15
    """

    return sql_df(
        records_sql,
        p
    )


# ==========================================
# 07.2 - تصميم بطاقات المؤشرات
# 07.2 - KPI Card Design
# ==========================================

def kpi_card(
    label,
    num,
    colour,
    icon,
    foot
):

    return (
        f'<div class="kpi-card {colour}">'
        f'<div class="kpi-icon">{icon}</div>'
        '<div>'
        f'<div class="kpi-title">{html.escape(label)}</div>'
        f'<div class="kpi-number">{html.escape(num)}</div>'
        f'<div class="kpi-foot">{html.escape(foot)}</div>'
        '</div>'
        '</div>'
    )


# ==========================================
# 08 - لوحة التحكم والصفحات
# 08 - Dashboard Layout and Pages
# ==========================================

if page == "Dashboard":

    # بطاقات مؤشرات الأداء
    # Main KPI cards
    ks = st.columns(4)

    metrics = [
        (
            t("إيرادات التشغيل", "Total Sales"),
            f"{total_revenue:,.2f}",
            "",
            "▥"
        ),
        (
            t("أرباح التشغيل", "Total Profit"),
            f"{total_profit:,.2f}",
            "green",
            "▤"
        ),
        (
            t("العملاء (الكل)", "Customers (All)"),
            f"{customer_count:,}",
            "purple",
            "♟"
        ),
        (
            t("سجلات النشاط", "Transactions"),
            f"{total_records:,}",
            "orange",
            "▦"
        )
    ]

    for col, (label, num, color, icon) in zip(
        ks,
        metrics
    ):

        with col:

            st.markdown(
                kpi_card(
                    label,
                    num,
                    color,
                    icon,
                    t(
                        "من قاعدة MySQL الفعلية",
                        "Live MySQL data"
                    )
                ),
                unsafe_allow_html=True
            )

    # الصف الأول من الرسوم
    # First chart row
    top = st.columns(3)

    with top[0]:

        with st.container(border=True):

            chart_box(
                t(
                    "المبيعات حسب المدينة",
                    "Sales by City"
                )
            )

            city_chart()

    with top[1]:

        with st.container(border=True):

            chart_box(
                t(
                    "الاتجاه الشهري للمبيعات",
                    "Monthly Sales Trend"
                )
            )

            monthly_chart()

    with top[2]:

        with st.container(border=True):

            chart_box(
                t(
                    "المبيعات والأرباح حسب القطاع",
                    "Sales & Profit by Sector"
                )
            )

            sector_chart()

    # الصف الثاني من الرسوم
    # Second chart row
    middle = st.columns([1.3, .9, 1])

    with middle[0]:

        with st.container(border=True):

            chart_box(
                t(
                    "توقعات المبيعات",
                    "Sales Forecast"
                )
            )

            forecast_chart()

    with middle[1]:

        with st.container(border=True):

            chart_box(
                t(
                    "توزيع المبيعات حسب المدينة",
                    "Sales Distribution by City"
                )
            )

            donut_chart()

    with middle[2]:

        with st.container(border=True):

            chart_box(
                t(
                    "خريطة الفروع",
                    "Branches Map"
                )
            )

            map_chart()

    # جدول أحدث العمليات
    # Recent transactions table
    with st.container(border=True):

        h, dl = st.columns(
            [4, 1],
            vertical_alignment="center"
        )

        with h:

            chart_box(
                t(
                    "أحدث العمليات",
                    "Recent Transactions"
                )
            )

        try:

            recent = export_recent()

            with dl:

                st.download_button(
                    t(
                        "تصدير البيانات",
                        "Export Data"
                    ),
                    data=recent.to_csv(
                        index=False
                    ).encode("utf-8-sig"),
                    file_name=(
                        "ai_riyada_recent_transactions.csv"
                    ),
                    mime="text/csv",
                    use_container_width=True
                )

            shown = display_table(recent)

            if not AR:

                shown = shown.rename(
                    columns={
                        "activity_date": "Date",
                        "record_id": "Transaction ID",
                        "branch_id": "Branch ID",
                        "city": "City",
                        "sector_name": "Sector",
                        "customer_id": "Customer ID",
                        "revenue": "Total Amount (SAR)",
                        "profit": "Profit (SAR)",
                        "source": "Source"
                    }
                )

            st.dataframe(
                shown,
                hide_index=True,
                use_container_width=True,
                height=280
            )

        except mysql.connector.Error as exc:

            st.warning(
                t(
                    "تعذر عرض العمليات الأخيرة: ",
                    "Could not load recent activity: "
                ) + str(exc)
            )

    # التحليل التفصيلي للمدن
    # Detailed city and branch breakdown
    if selected_cities:

        with st.expander(
            t(
                "التحليل التفصيلي للمدن والفروع",
                "Detailed City and Branch Breakdown"
            )
        ):

            z = (
                activity.groupby(
                    [
                        "city",
                        "sector_name",
                        "branch_id"
                    ],
                    as_index=False
                ).revenue.sum()
                if not activity.empty
                else pd.DataFrame()
            )

            if z.empty:

                st.info(
                    t(
                        "لا توجد عمليات ضمن الاختيارات",
                        "No activity for selections"
                    )
                )

            else:

                for city in selected_cities:

                    zc = z[
                        z.city == city
                    ].copy()

                    if zc.empty:
                        continue

                    winner = (
                        zc.groupby(
                            "sector_name"
                        ).revenue.sum().idxmax()
                    )

                    st.markdown(
                        f"**{html.escape(city_label(city))}** — "
                        + t(
                            "أعلى قطاع: ",
                            "Top sector: "
                        )
                        + f"**{html.escape(sector_label(winner))}**"
                    )

                    zc["label"] = (
                        zc.sector_name.map(
                            sector_label
                        )
                        + " · "
                        + t("فرع ", "Branch ")
                        + zc.branch_id.astype(str)
                    )

                    zc = zc.sort_values("revenue")

                    lo = float(zc.revenue.min())
                    hi = float(zc.revenue.max())

                    fig = px.bar(
                        zc,
                        x="revenue",
                        y="label",
                        orientation="h",
                        color="revenue",
                        text="revenue",
                        color_continuous_scale=[
                            "#dc2626",
                            "#f59e0b",
                            "#60a5fa",
                            "#2563eb"
                        ],
                        range_color=(
                            lo,
                            hi if hi > lo else lo + 1
                        )
                    )

                    theme(
                        fig,
                        max(
                            290,
                            40 * len(zc) + 110
                        )
                    )

                    fig.update_traces(
                        textposition="outside",
                        texttemplate="%{text:,.0f}"
                    )

                    fig.update_layout(
                        coloraxis_showscale=False,
                        margin=dict(
                            l=4,
                            r=85,
                            t=0,
                            b=20
                        )
                    )

                    fig.update_yaxes(
                        automargin=True,
                        title=None
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True,
                        config=CONFIG
                    )


# ==========================================
# 08.1 - صفحة تحليل المبيعات
# 08.1 - Sales Analysis Page
# ==========================================

elif page == "Sales":

    with st.container(border=True):

        chart_box(
            t(
                "الإيرادات حسب المدينة",
                "Operating Revenue by City"
            )
        )

        city_chart()

    with st.container(border=True):

        chart_box(
            t(
                "الاتجاه الشهري",
                "Monthly Revenue"
            )
        )

        monthly_chart()

    st.metric(
        t(
            "إجمالي إيرادات التشغيل",
            "Total Operating Revenue"
        ),
        f"{total_revenue:,.2f} SAR"
    )


# ==========================================
# 08.2 - صفحة العملاء
# 08.2 - Customers Page
# ==========================================

elif page == "Customers":

    st.metric(
        t(
            "العملاء المسجلون (الكل)",
            "Registered Customers (All)"
        ),
        f"{customer_count:,}"
    )

    st.info(
        t(
            "عدد العملاء هنا شامل قاعدة البيانات، "
            "ولا يتغير مع فلاتر الأنشطة.",
            "Customer count is database-wide "
            "and is not filtered by operating activity."
        )
    )


# ==========================================
# 08.3 - صفحة الفروع
# 08.3 - Branches Page
# ==========================================

elif page == "Branches":

    st.dataframe(
        display_table(available_branches),
        hide_index=True,
        use_container_width=True
    )

    with st.container(border=True):

        chart_box(
            t(
                "خريطة الفروع",
                "Branches Map"
            )
        )

        map_chart()

    if not activity.empty:

        summary = activity.groupby(
            [
                "city",
                "branch_id",
                "sector_name"
            ],
            as_index=False
        )[["revenue", "profit"]].sum()

        st.dataframe(
            display_table(summary),
            hide_index=True,
            use_container_width=True
        )


# ==========================================
# 08.4 - صفحة القطاعات
# 08.4 - Sectors Page
# ==========================================

elif page == "Sectors":

    with st.container(border=True):

        chart_box(
            t(
                "إيرادات وأرباح القطاعات",
                "Sector Revenue & Profit"
            )
        )

        sector_chart()

    if not activity.empty:

        overview = activity.groupby(
            "sector_name",
            as_index=False
        )[
            [
                "revenue",
                "profit",
                "activity_count"
            ]
        ].sum()

        st.dataframe(
            display_table(overview),
            hide_index=True,
            use_container_width=True
        )

    if investments.empty:

        st.info(
            t(
                "لا توجد استثمارات ضمن الفلاتر.",
                "No investment records for this selection."
            )
        )

    else:

        st.subheader(
            t(
                "الاستثمارات (منفصلة عن المبيعات)",
                "Investments (Not Sales)"
            )
        )

        a, b, c = st.columns(3)

        a.metric(
            t(
                "رأس المال المستثمر",
                "Invested Amount"
            ),
            f"{investments.invested_amount.sum():,.2f}"
        )

        b.metric(
            t(
                "القيمة الحالية",
                "Current Value"
            ),
            f"{investments.current_value.sum():,.2f}"
        )

        c.metric(
            t(
                "الربح / الخسارة",
                "Profit / Loss"
            ),
            f"{investments.profit_loss.sum():,.2f}"
        )


# ==========================================
# 08.5 - صفحة التنبؤ
# 08.5 - Forecast Page
# ==========================================

elif page == "Forecast":

    with st.container(border=True):

        chart_box(
            t(
                "التنبؤ بالمبيعات",
                "Sales Forecast"
            )
        )

        forecast_chart()

    st.caption(
        t(
            "الملف الناتج من نموذج 08_ml_predictions.py؛ "
            "لا يمثل توقعات القطاعات المستقلة.",
            "Forecast from 08_ml_predictions.py; "
            "it does not predict specialized-sector revenue."
        )
    )


# ==========================================
# 08.6 - صفحة الخريطة
# 08.6 - Map Page
# ==========================================

elif page == "Map":

    with st.container(border=True):

        chart_box(
            t(
                "خريطة الفروع",
                "Branches Map"
            )
        )

        map_chart()

    st.dataframe(
        display_table(available_branches),
        hide_index=True,
        use_container_width=True
    )



# ==========================================
# 08.7 - صفحة التقارير والطباعة PDF
# 08.7 - Reports and Printable PDF
# ==========================================

elif page == "Reports":

    st.subheader(
        t(
            "التقارير المالية والتصدير",
            "Financial Reports & Export"
        )
    )

    if activity.empty:
        st.info(
            t(
                "لا توجد عمليات تطابق الفلاتر المحددة.",
                "No operating records match the selected filters."
            )
        )

    else:
        # تجميع البيانات الحقيقية بعد تطبيق الفلاتر
        # Aggregate real data after applying filters

        report = (
            activity.groupby(
                ["city", "sector_name", "branch_id"],
                as_index=False
            )[
                ["revenue", "profit", "activity_count"]
            ]
            .sum()
            .sort_values(
                ["city", "sector_name", "branch_id"]
            )
        )

        # مؤشرات التقرير
        # Report KPI summary

        col1, col2, col3 = st.columns(3)

        col1.metric(
            t("إجمالي الإيرادات", "Total Revenue"),
            f"{report['revenue'].sum():,.2f} SAR"
        )

        col2.metric(
            t("إجمالي الأرباح", "Total Profit"),
            f"{report['profit'].sum():,.2f} SAR"
        )

        col3.metric(
            t("عدد العمليات", "Transactions"),
            f"{int(report['activity_count'].sum()):,}"
        )

        # الجدول المترجم
        # Bilingual report table

        st.dataframe(
            display_table(report),
            hide_index=True,
            use_container_width=True
        )

        # تجهيز CSV حسب اللغة المختارة
        # Generate localized CSV

        csv_data = display_table(report).to_csv(
            index=False
        ).encode("utf-8-sig")

        download_csv, download_pdf = st.columns(2)

        with download_csv:

            st.download_button(
                t("تنزيل CSV", "Download CSV"),
                data=csv_data,
                file_name="AI_Riyada_Revenue_Report.csv",
                mime="text/csv",
                use_container_width=True
            )

        # إنشاء ملف PDF قابل للطباعة
        # Create printable PDF

        with download_pdf:

            try:
                from riyada_pdf_report import create_riyada_pdf

                pdf_data = create_riyada_pdf(
                    report=report,
                    start_date=start_date,
                    end_date=end_date,
                    arabic=AR
                )

                st.download_button(
                    t(
                        "تنزيل PDF للطباعة",
                        "Download Printable PDF"
                    ),
                    data=pdf_data,
                    file_name=(
                        "AI_Riyada_Report_AR.pdf"
                        if AR
                        else "AI_Riyada_Report_EN.pdf"
                    ),
                    mime="application/pdf",
                    use_container_width=True
                )

            except (
                ImportError,
                FileNotFoundError,
                ValueError
            ) as exc:

                st.error(str(exc))

        # تعليمات الطباعة
        # Printing instructions

        st.caption(
            t(
                "نزّل PDF وافتحه ثم اضغط Ctrl+P للطباعة. "
                "يعكس التقرير الفلاتر والتواريخ المحددة، "
                "ولا يشمل الاستثمارات.",
                "Download and open the PDF, then press "
                "Ctrl+P to print. The report reflects "
                "selected filters and dates; investments "
                "are excluded."
            )
        )


    st.caption(
        t(
            "ملف PDF لم يُنشأ بعد؛ لا يظهر زر وهمي.",
            "PDF export is not implemented yet."
        )
    )


# ==========================================
# 09 - تذييل الصفحة
# 09 - Dashboard Footer
# ==========================================

st.caption(
    t(
        "AI Riyada Group | متصل بقاعدة MySQL "
        "· أرقام الرسوم من البيانات المخزنة",
        "AI Riyada Group | Connected to MySQL "
        "· No synthetic chart values"
    )
)
