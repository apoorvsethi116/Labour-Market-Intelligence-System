
import pandas as pd
import numpy as np
import joblib
import os

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline


# ==========================================
# 1. LOAD SYNTHETIC DATA
# ==========================================

df = pd.read_csv("data/synthetic_lmis_panel.csv")

df["period"] = pd.to_datetime(
    df["period"]
)

print("Dataset loaded:", df.shape)


# ==========================================
# 2. PREPARE TRAINING DATA
# ==========================================

features = [
    "city",
    "sector",
    "occupation",
    "year",
    "month",
    "job_posting_demand_proxy",
    "demand_rolling_mean_3",
    "demand_rolling_mean_6",
    "month_sin",
    "month_cos"
]

target = "target_demand_next_month"

train_df = df.dropna(
    subset=[target]
).copy()

X = train_df[features]
y = train_df[target]


# ==========================================
# 3. PREPROCESSING
# ==========================================

categorical_features = [
    "city",
    "sector",
    "occupation"
]

numerical_features = [
    "year",
    "month",
    "job_posting_demand_proxy",
    "demand_rolling_mean_3",
    "demand_rolling_mean_6",
    "month_sin",
    "month_cos"
]

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        ),
        (
            "numerical",
            "passthrough",
            numerical_features
        )
    ]
)


# ==========================================
# 4. TRAIN FINAL FORECASTING MODEL
# ==========================================

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "regressor",
            RandomForestRegressor(
                n_estimators=200,
                max_depth=10,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            )
        )
    ]
)

print("\nTraining final model on all labelled data...")

model.fit(X, y)

os.makedirs("models", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

joblib.dump(
    model,
    "models/lmis_forecasting_model.pkl"
)

print("Forecasting model saved!")


# ==========================================
# 5. RECURSIVE FORECASTING FUNCTION
# ==========================================

def forecast_occupation(group, months=6):

    group = group.sort_values("period")

    # Historical demand values
    history = (
        group["job_posting_demand_proxy"]
        .astype(float)
        .tolist()
    )

    # Last observed month
    current_period = group["period"].max().to_period("M")

    # Occupation information
    city = group["city"].iloc[0]
    sector = group["sector"].iloc[0]
    occupation = group["occupation"].iloc[0]

    forecasts = []

    for step in range(months):

        # Features from available history
        current_demand = history[-1]

        rolling_3 = np.mean(history[-3:])
        rolling_6 = np.mean(history[-6:])

        month = current_period.month
        year = current_period.year

        month_sin = np.sin(
            2 * np.pi * month / 12
        )

        month_cos = np.cos(
            2 * np.pi * month / 12
        )

        # Prepare model input
        input_data = pd.DataFrame([{
            "city": city,
            "sector": sector,
            "occupation": occupation,
            "year": year,
            "month": month,
            "job_posting_demand_proxy": current_demand,
            "demand_rolling_mean_3": rolling_3,
            "demand_rolling_mean_6": rolling_6,
            "month_sin": month_sin,
            "month_cos": month_cos
        }])

        # Predict next month
        prediction = float(
            model.predict(input_data)[0]
        )

        prediction = max(0, prediction)

        # Next month is the prediction target
        target_period = current_period + 1

        forecasts.append({
            "city": city,
            "sector": sector,
            "occupation": occupation,
            "forecast_period": str(target_period),
            "predicted_demand": round(prediction, 2),
            "predicted_demand_rounded": int(round(prediction)),
            "data_origin": "SYNTHETIC_FORECAST",
            "forecast_step": step + 1
        })

        # Add prediction to history for next iteration
        history.append(prediction)

        current_period = target_period

    return forecasts


# ==========================================
# 6. FORECAST ALL CITY-OCCUPATION GROUPS
# ==========================================

all_forecasts = []

groups = df.groupby(
    ["city", "sector", "occupation"]
)

print("\nGenerating six-month forecasts...")

for _, group in groups:

    forecast = forecast_occupation(
        group,
        months=6
    )

    all_forecasts.extend(forecast)


# ==========================================
# 7. SAVE FORECAST RESULTS
# ==========================================

forecast_df = pd.DataFrame(all_forecasts)

forecast_df.to_csv(
    "outputs/six_month_demand_forecast.csv",
    index=False
)

print("\nForecast generated successfully!")

print("\nTotal forecast records:", len(forecast_df))

print("\nSample forecasts:")

print(
    forecast_df[
        (forecast_df["city"] == "Indore") &
        (forecast_df["occupation"] == "Software Developer")
    ].to_string(index=False)
)

print("\nSaved to:")
print("outputs/six_month_demand_forecast.csv")
