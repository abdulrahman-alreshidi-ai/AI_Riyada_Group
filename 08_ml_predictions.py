
# ============================================================
# AI Riyada Group - Sales Forecasting
# تدريب ومقارنة النماذج والتنبؤ بالمبيعات لمدة 30 يوماً
# ============================================================

import os
from pathlib import Path

import numpy as np
import pandas as pd
import mysql.connector

from dotenv import load_dotenv

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import (
    RandomForestRegressor,
    ExtraTreesRegressor,
    HistGradientBoostingRegressor
)

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# ============================================================
# 1. إعداد المسارات والاتصال بقاعدة البيانات
# ============================================================

ROOT = Path(__file__).resolve().parent

load_dotenv(ROOT / ".env")

connection = None
cursor = None

try:

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor(dictionary=True)

    print("=" * 55)
    print("AI RIYADA GROUP - SALES FORECAST")
    print("=" * 55)


    # ========================================================
    # 2. قراءة بيانات المبيعات الفعلية
    # ========================================================

    cursor.execute("""
        SELECT
            DATE(sale_date) AS sale_date,
            SUM(total_amount) AS total_amount
        FROM sales
        GROUP BY DATE(sale_date)
        ORDER BY DATE(sale_date)
    """)

    rows = cursor.fetchall()

    if not rows:
        raise ValueError("No sales data found in database.")

    sales_df = pd.DataFrame(rows)

    sales_df["sale_date"] = pd.to_datetime(
        sales_df["sale_date"]
    )

    sales_df["total_amount"] = pd.to_numeric(
        sales_df["total_amount"],
        errors="coerce"
    )

    sales_df = sales_df.dropna(
        subset=["sale_date", "total_amount"]
    )

    daily_sales = (
        sales_df
        .groupby("sale_date")["total_amount"]
        .sum()
        .sort_index()
    )

    # إنشاء تقويم يومي متصل
    daily_sales = daily_sales.asfreq("D", fill_value=0)

    if len(daily_sales) < 100:
        raise ValueError(
            "Not enough daily sales history for reliable testing."
        )

    print("\nData Information")
    print("Total days:", len(daily_sales))
    print("First date:", daily_sales.index.min().date())
    print("Last date:", daily_sales.index.max().date())
    print("Average sales:", round(daily_sales.mean(), 2))


    # ========================================================
    # 3. تجهيز الخصائص التي يتعلم منها النموذج
    # ========================================================

    def create_features(history, current_date, start_date):

        history = list(history)

        if len(history) < 28:
            raise ValueError(
                "At least 28 previous days are required."
            )

        date = pd.Timestamp(current_date)

        features = {

            "year": date.year,
            "month": date.month,
            "day": date.day,

            "day_of_week": date.dayofweek,
            "day_of_year": date.dayofyear,
            "week_of_year": int(date.isocalendar().week),

            "quarter": date.quarter,

            "days_from_start": (
                date - start_date
            ).days,

            "month_sin": np.sin(
                2 * np.pi * date.month / 12
            ),

            "month_cos": np.cos(
                2 * np.pi * date.month / 12
            ),

            "weekday_sin": np.sin(
                2 * np.pi * date.dayofweek / 7
            ),

            "weekday_cos": np.cos(
                2 * np.pi * date.dayofweek / 7
            ),

            "is_weekend": int(date.dayofweek >= 5),

            "lag_1": history[-1],
            "lag_2": history[-2],
            "lag_7": history[-7],
            "lag_14": history[-14],
            "lag_28": history[-28],

            "rolling_7": np.mean(history[-7:]),
            "rolling_14": np.mean(history[-14:]),
            "rolling_28": np.mean(history[-28:]),

            "std_7": np.std(history[-7:]),
            "std_14": np.std(history[-14:]),

        }

        return features


    # ========================================================
    # 4. بناء بيانات التدريب والاختبار
    # ========================================================

    values = daily_sales.to_numpy(dtype=float)

    dates = daily_sales.index

    start_date = dates.min()

    X_rows = []
    y_values = []

    for i in range(28, len(values)):

        feature_row = create_features(
            values[:i],
            dates[i],
            start_date
        )

        X_rows.append(feature_row)

        y_values.append(values[i])

    X = pd.DataFrame(X_rows)

    y = np.array(y_values)

    # تقسيم زمني: الماضي للتدريب والمستقبل للاختبار
    split_index = int(len(X) * 0.80)

    X_train = X.iloc[:split_index]
    X_test = X.iloc[split_index:]

    y_train = y[:split_index]
    y_test = y[split_index:]

    print("\nTraining days:", len(X_train))
    print("Testing days:", len(X_test))


    # ========================================================
    # 5. إنشاء النماذج
    # ========================================================

    models = {

        "Linear Regression": LinearRegression(),

        "Random Forest": RandomForestRegressor(
            n_estimators=300,
            max_features=0.9,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1
        ),

        "Extra Trees": ExtraTreesRegressor(
            n_estimators=300,
            max_features=0.9,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1
        ),

        "Hist Gradient Boosting": HistGradientBoostingRegressor(
            max_iter=200,
            learning_rate=0.05,
            max_leaf_nodes=15,
            l2_regularization=1.0,
            random_state=42
        )

    }


    # ========================================================
    # 6. مقارنة النماذج
    # ========================================================

    results = []

    trained_models = {}

    for name, model in models.items():

        print("\nTesting:", name)

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        mae = mean_absolute_error(
            y_test,
            predictions
        )

        rmse = np.sqrt(
            mean_squared_error(
                y_test,
                predictions
            )
        )

        r2 = r2_score(
            y_test,
            predictions
        )

        results.append({

            "model": name,
            "MAE": round(mae, 2),
            "RMSE": round(rmse, 2),
            "R2": round(r2, 4)

        })

        trained_models[name] = model

        print("MAE:", round(mae, 2))
        print("RMSE:", round(rmse, 2))
        print("R2:", round(r2, 4))


    # ========================================================
    # 7. مقارنة النموذج المرجعي
    # ========================================================

    baseline_predictions = X_test["lag_7"].to_numpy()

    baseline_mae = mean_absolute_error(
        y_test,
        baseline_predictions
    )

    baseline_rmse = np.sqrt(
        mean_squared_error(
            y_test,
            baseline_predictions
        )
    )

    baseline_r2 = r2_score(
        y_test,
        baseline_predictions
    )

    results.append({

        "model": "Previous Week Baseline",
        "MAE": round(baseline_mae, 2),
        "RMSE": round(baseline_rmse, 2),
        "R2": round(baseline_r2, 4)

    })


    # ========================================================
    # 8. عرض وحفظ نتائج المقارنة
    # ========================================================

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        by="MAE"
    )

    print("\n" + "=" * 55)
    print("MODEL COMPARISON")
    print("=" * 55)

    print(results_df.to_string(index=False))

    results_df.to_csv(
        ROOT / "forecast_model_metrics.csv",
        index=False
    )


    # اختيار أفضل نموذج من النماذج المدربة
    best_name = min(
        trained_models,
        key=lambda name: next(
            item["MAE"]
            for item in results
            if item["model"] == name
        )
    )

    print("\nBest Model:", best_name)


    # ========================================================
    # 9. إعادة تدريب أفضل نموذج على كامل البيانات
    # ========================================================

    best_model = models[best_name]

    best_model.fit(X, y)

    print("\nFinal model trained on all available days.")


    # ========================================================
    # 10. التنبؤ بالمبيعات لمدة 30 يوماً
    # ========================================================

    history = values.tolist()

    last_date = dates.max()

    future_predictions = []

    for i in range(1, 31):

        next_date = last_date + pd.Timedelta(days=i)

        future_features = create_features(
            history,
            next_date,
            start_date
        )

        future_df = pd.DataFrame([
            future_features
        ])

        predicted_sales = float(
            best_model.predict(future_df)[0]
        )

        # منع القيم السالبة
        predicted_sales = max(
            0,
            predicted_sales
        )

        future_predictions.append({

            "date": next_date.strftime("%Y-%m-%d"),

            "predicted_sales": round(
                predicted_sales,
                2
            )

        })

        # استخدام التوقع في حساب اليوم التالي
        history.append(predicted_sales)


    # ========================================================
    # 11. حفظ ملف التوقعات
    # ========================================================

    forecast_df = pd.DataFrame(
        future_predictions
    )

    forecast_path = ROOT / "future_sales_forecast.csv"

    forecast_df.to_csv(
        forecast_path,
        index=False
    )

    print("\n" + "=" * 55)
    print("FUTURE SALES FORECAST")
    print("=" * 55)

    print(forecast_df.to_string(index=False))

    print("\nForecast saved:", forecast_path)

    print(
        "\nModel comparison saved:",
        ROOT / "forecast_model_metrics.csv"
    )

    print("\nForecast completed successfully!")


finally:

    if cursor is not None:
        cursor.close()

    if connection is not None:
        connection.close()
