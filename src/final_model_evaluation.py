
import pandas as pd
import numpy as np
import joblib
import json
import os

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from xgboost import XGBRegressor


# 1. LOAD DATA
df = pd.read_csv("data/synthetic_lmis_panel.csv")

df = df.dropna(
    subset=["target_demand_next_month"]
).copy()

# 2. FEATURES
features = [
    "city", "sector", "occupation",
    "year", "month",
    "job_posting_demand_proxy",
    "demand_rolling_mean_3",
    "demand_rolling_mean_6",
    "month_sin", "month_cos"
]

target = "target_demand_next_month"

X = df[features]
y = df[target]

categorical = ["city", "sector", "occupation"]

numerical = [
    "year", "month",
    "job_posting_demand_proxy",
    "demand_rolling_mean_3",
    "demand_rolling_mean_6",
    "month_sin", "month_cos"
]


def make_preprocessor():
    return ColumnTransformer([
        (
            "cat",
            OneHotEncoder(handle_unknown="ignore"),
            categorical
        ),
        ("num", "passthrough", numerical)
    ])


def make_models():
    return {
        "Linear Regression": Pipeline([
            ("preprocessor", make_preprocessor()),
            ("model", LinearRegression())
        ]),

        "Random Forest": Pipeline([
            ("preprocessor", make_preprocessor()),
            ("model", RandomForestRegressor(
                n_estimators=200,
                max_depth=10,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            ))
        ]),

        "XGBoost": Pipeline([
            ("preprocessor", make_preprocessor()),
            ("model", XGBRegressor(
                n_estimators=300,
                max_depth=4,
                learning_rate=0.05,
                subsample=0.9,
                colsample_bytree=0.9,
                objective="reg:squarederror",
                random_state=42,
                n_jobs=-1
            ))
        ])
    }


# 3. CHRONOLOGICAL SPLITS
train_mask = df["period"] <= "2024-08"

validation_mask = (
    (df["period"] >= "2024-09") &
    (df["period"] <= "2024-12")
)

test_mask = df["period"] >= "2025-01"

X_train, y_train = X[train_mask], y[train_mask]
X_val, y_val = X[validation_mask], y[validation_mask]
X_test, y_test = X[test_mask], y[test_mask]

print("Training:", len(X_train))
print("Validation:", len(X_val))
print("Final testing:", len(X_test))


# 4. SELECT MODEL USING VALIDATION DATA
models = make_models()

validation_results = []

for name, model in models.items():

    print("\nTraining:", name)

    model.fit(X_train, y_train)

    predictions = model.predict(X_val)

    mae = mean_absolute_error(y_val, predictions)

    validation_results.append({
        "Model": name,
        "Validation_MAE": mae
    })

validation_df = pd.DataFrame(validation_results)

validation_df = validation_df.sort_values(
    "Validation_MAE"
)

print("\nVALIDATION RESULTS")
print(validation_df.to_string(index=False))

best_name = validation_df.iloc[0]["Model"]

print("\nSelected model:", best_name)


# 5. RETRAIN SELECTED MODEL ON TRAIN + VALIDATION
combined_mask = train_mask | validation_mask

X_combined = X[combined_mask]
y_combined = y[combined_mask]

final_model = make_models()[best_name]

final_model.fit(X_combined, y_combined)


# 6. FINAL TEST EVALUATION
predictions = final_model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)

rmse = np.sqrt(
    mean_squared_error(y_test, predictions)
)

r2 = r2_score(y_test, predictions)

baseline = X_test["job_posting_demand_proxy"]

baseline_mae = mean_absolute_error(
    y_test,
    baseline
)

print("\nFINAL TEST RESULTS")
print("Selected model:", best_name)
print("MAE:", round(mae, 4))
print("RMSE:", round(rmse, 4))
print("R2:", round(r2, 4))
print("Baseline MAE:", round(baseline_mae, 4))


# 7. SAVE FINAL MODEL AND RESULTS
os.makedirs("models", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

joblib.dump(
    final_model,
    "models/final_lmis_model.pkl"
)

results = X_test.copy()

results["target_period"] = (
    df.loc[X_test.index, "target_period"].values
)

results["actual_demand"] = y_test.values
results["predicted_demand"] = predictions

results.to_csv(
    "outputs/final_test_predictions.csv",
    index=False
)

summary = {
    "selected_model": best_name,
    "validation_results": validation_results,
    "final_test_mae": float(mae),
    "final_test_rmse": float(rmse),
    "final_test_r2": float(r2),
    "baseline_mae": float(baseline_mae),
    "beats_baseline": bool(mae < baseline_mae),
    "data_type": "Synthetic"
}

with open(
    "outputs/final_evaluation.json",
    "w"
) as file:
    json.dump(summary, file, indent=4)

print("\nFinal model saved successfully!")
