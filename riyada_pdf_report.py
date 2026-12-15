
# -*- coding: utf-8 -*-

# ==========================================
# AI Riyada Group
# إنشاء تقارير PDF باللغة العربية والإنجليزية
# ==========================================

from io import BytesIO
from pathlib import Path

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


# ==========================================
# تجهيز الخط العربي
# ==========================================

def load_fonts():

    font_path = Path(r"C:\Windows\Fonts\arial.ttf")
    bold_path = Path(r"C:\Windows\Fonts\arialbd.ttf")

    if not font_path.exists():
        raise FileNotFoundError("لم يتم العثور على خط Arial")

    pdfmetrics.registerFont(TTFont("Riyada", str(font_path)))

    if bold_path.exists():
        pdfmetrics.registerFont(TTFont("RiyadaBold", str(bold_path)))
    else:
        pdfmetrics.registerFont(TTFont("RiyadaBold", str(font_path)))


# ==========================================
# معالجة النص العربي
# ==========================================

def format_text(value, arabic):

    text = str(value)

    if arabic:
        import arabic_reshaper
        from bidi.algorithm import get_display

        text = arabic_reshaper.reshape(text)
        text = get_display(text)

    return text


# ==========================================
# الدالة الرئيسية لإنشاء PDF
# ==========================================

def create_riyada_pdf(
    report,
    start_date,
    end_date,
    arabic=False
):

    # التأكد من وجود البيانات

    if report is None or report.empty:
        raise ValueError("لا توجد بيانات لإنشاء التقرير")

    # تجهيز الخطوط

    load_fonts()

    # التحقق من الأعمدة المطلوبة

    required = [
        "city",
        "sector_name",
        "branch_id",
        "revenue",
        "profit",
        "activity_count"
    ]

    missing = [
        col for col in required
        if col not in report.columns
    ]

    if missing:
        raise ValueError(
            "الأعمدة المفقودة: " + ", ".join(missing)
        )

    # إنشاء نسخة من البيانات

    df = report.copy()

    # تحويل القيم المالية إلى أرقام

    for col in ["revenue", "profit", "activity_count"]:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        ).fillna(0)

    # تجهيز ملف PDF في الذاكرة

    output = BytesIO()

    width, height = landscape(A4)

    pdf = canvas.Canvas(
        output,
        pagesize=landscape(A4)
    )

    # ألوان التصميم

    navy = colors.HexColor("#0A224A")
    blue = colors.HexColor("#1C6DE6")
    light = colors.HexColor("#EDF4FF")

    # هوامش الصفحة

    margin = 35

    # ==========================================
    # كتابة النص
    # ==========================================

    def write_text(text, x, y, size=9, bold=False):

        pdf.setFont(
            "RiyadaBold" if bold else "Riyada",
            size
        )

        pdf.setFillColor(navy)

        pdf.drawString(
            x,
            y,
            format_text(text, arabic)
        )

    # ==========================================
    # رأس الصفحة
    # ==========================================

    def draw_header(page_number):

        # خلفية العنوان

        pdf.setFillColor(navy)

        pdf.rect(
            0,
            height - 75,
            width,
            75,
            fill=1,
            stroke=0
        )

        # اسم المجموعة

        pdf.setFillColor(colors.white)

        pdf.setFont("RiyadaBold", 20)

        pdf.drawString(
            margin,
            height - 40,
            "AI Riyada Group"
        )

        pdf.setFont("Riyada", 9)

        pdf.drawString(
            margin,
            height - 57,
            "BUSINESS INTELLIGENCE | DATA ANALYTICS"
        )

        # عنوان التقرير

        title = (
            "تقرير الإيرادات والأرباح"
            if arabic
            else "Revenue & Profit Report"
        )

        write_text(
            title,
            margin,
            height - 110,
            16,
            True
        )

        # التاريخ

        write_text(
            f"{start_date} - {end_date}",
            margin,
            height - 130,
            9
        )

        # مؤشرات الأداء

        total_revenue = df["revenue"].sum()
        total_profit = df["profit"].sum()
        total_operations = df["activity_count"].sum()

        cards = [
            (
                "إجمالي الإيرادات" if arabic else "Total Revenue",
                f"{total_revenue:,.2f} SAR"
            ),
            (
                "إجمالي الأرباح" if arabic else "Total Profit",
                f"{total_profit:,.2f} SAR"
            ),
            (
                "عدد العمليات" if arabic else "Transactions",
                f"{total_operations:,.0f}"
            )
        ]

        card_width = 240
        card_y = height - 205

        for i, (label, value) in enumerate(cards):

            x = margin + i * 250

            pdf.setFillColor(light)

            pdf.roundRect(
                x,
                card_y,
                card_width,
                52,
                7,
                fill=1,
                stroke=0
            )

            write_text(label, x + 10, card_y + 32, 9)

            write_text(value, x + 10, card_y + 10, 13, True)

        # عنوان الجدول

        columns = (
            [
                "المدينة",
                "القطاع",
                "رقم الفرع",
                "الإيرادات",
                "الأرباح",
                "العمليات"
            ]
            if arabic
            else [
                "City",
                "Sector",
                "Branch",
                "Revenue",
                "Profit",
                "Operations"
            ]
        )

        column_widths = [95, 125, 75, 125, 125, 100]

        table_y = height - 235

        pdf.setFillColor(blue)

        pdf.roundRect(
            margin,
            table_y - 12,
            sum(column_widths),
            25,
            4,
            fill=1,
            stroke=0
        )

        x = margin

        for label, col_width in zip(columns, column_widths):

            pdf.setFillColor(colors.white)
            pdf.setFont("RiyadaBold", 8)

            pdf.drawString(
                x + 5,
                table_y - 3,
                format_text(label, arabic)
            )

            x += col_width

        return table_y - 28, column_widths

    # ==========================================
    # كتابة بيانات الجدول
    # ==========================================

    page_number = 1

    y, column_widths = draw_header(page_number)

    for index, row in df.iterrows():

        # إضافة صفحة جديدة عند امتلاء الصفحة

        if y < 55:

            pdf.showPage()

            page_number += 1

            y, column_widths = draw_header(page_number)

        values = [
            row["city"],
            row["sector_name"],
            row["branch_id"],
            f'{row["revenue"]:,.2f}',
            f'{row["profit"]:,.2f}',
            f'{row["activity_count"]:,.0f}'
        ]

        # خلفية الصفوف بالتناوب

        if index % 2 == 0:

            pdf.setFillColor(light)

            pdf.rect(
                margin,
                y - 11,
                sum(column_widths),
                22,
                fill=1,
                stroke=0
            )

        x = margin

        for value, col_width in zip(values, column_widths):

            pdf.setFillColor(navy)
            pdf.setFont("Riyada", 8)

            text = format_text(value, arabic)

            # تقصير النص إذا كان أطول من الخلية

            while (
                text
                and pdfmetrics.stringWidth(text, "Riyada", 8)
                > col_width - 10
            ):
                text = text[:-1]

            pdf.drawString(
                x + 5,
                y - 3,
                text
            )

            x += col_width

        y -= 22

    # ==========================================
    # إنهاء التقرير
    # ==========================================

    pdf.save()

    output.seek(0)

    return output.getvalue()


# ==========================================
# نهاية ملف تقارير AI Riyada Group
# ==========================================