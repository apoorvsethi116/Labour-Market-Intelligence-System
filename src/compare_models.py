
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


# ==========================================
# 1. LOAD DATA
# ==========================================

df = pd.read_csv("data/synthetic_lmis_panel.csv")

df = df.dropna(
    subset=["target_demand_next_month"]
).copy()

print("Dataset loaded:", df.shape)


# ==========================================
# 2. SELECT FEATURES AND TARGET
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

X = df[features]
y = df[target]


# ==========================================
# 3. CHRONOLOGICAL TRAIN-TEST SPLIT
# ==========================================

train_mask = df["period"] <= "2024-12"

X_train = X[train_mask]
X_test = X[~train_mask]

y_train = y[train_mask]
y_test = y[~train_mask]

print("Training records:", len(X_train))
print("Testing records:", len(X_test))


# ==========================================
# 4. PREPROCESSING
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

def create_preprocessor():

    return ColumnTransformer(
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
# 5. DEFINE MODELS
# ==========================================

models = {

    "Linear Regression": Pipeline([
        ("preprocessor", create_preprocessor()),
        ("regressor", LinearRegression())
    ]),

    "Random Forest": Pipeline([
        ("preprocessor", create_preprocessor()),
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
    ]),

    "XGBoost": Pipeline([
        ("preprocessor", create_preprocessor()),
        (
            "regressor",
            XGBRegressor(
                n_estimators=300,
                max_depth=4,
                learning_rate=0.05,
                subsample=0.9,
                colsample_bytree=0.9,
                objective="reg:squarederror",
                random_state=42,
                n_jobs=-1
            )
        )
    ])
}


# ==========================================
# 6. BASELINE
# ==========================================

baseline_predictions = X_test[
    "job_posting_demand_proxy"
]

baseline_mae = mean_absolute_error(
    y_test,
    baseline_predictions
)

print("\nBaseline MAE:", round(baseline_mae, 2))


# ==========================================
# 7. TRAIN AND EVALUATE MODELS
# ==========================================

results = []
trained_models = {}

for name, model in models.items():

    print(f"\nTraining {name}...")

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(
        y_test,
        predictions
    )

    rmse = np.sqrt(
        mean_squared_error(y_test, predictions)
    )

    r2 = r2_score(
        y_test,
        predictions
    )

    results.append({
        "Model": name,
        "MAE": round(mae, 4),
        "RMSE": round(rmse, 4),
        "R2": round(r2, 4)
    })

    trained_models[name] = model

    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))
    print("R2:", round(r2, 4))


# ==========================================
# 8. COMPARE RESULTS
# ==========================================

comparison = pd.DataFrame(results)

comparison = comparison.sort_values(
    by="MAE"
)

print("\n========== MODEL COMPARISON ==========")
print(comparison.to_string(index=False))

os.makedirs("outputs", exist_ok=True)
os.makedirs("models", exist_ok=True)

comparison.to_csv(
    "outputs/model_comparison.csv",
    index=False
)


# ==========================================
# 9. SELECT BEST CANDIDATE
# ==========================================

best_name = comparison.iloc[0]["Model"]

best_model = trained_models[best_name]

best_mae = float(comparison.iloc[0]["MAE"])

# Save the candidate even if it does not beat baseline.
joblib.dump(
    best_model,
    "models/best_lmis_candidate.pkl"
)

# Generate predictions from the selected candidate.
best_predictions = best_model.predict(X_test)

prediction_results = X_test.copy()

prediction_results["target_period"] = (
    df.loc[X_test.index, "target_period"].values
)

prediction_results["actual_demand"] = y_test.values

prediction_results["predicted_demand"] = best_predictions

prediction_results.to_csv(
    "outputs/best_model_predictions.csv",
    index=False
)

beats_baseline = best_mae < baseline_mae

summary = {
    "best_candidate": best_name,
    "best_mae": best_mae,
    "baseline_mae": float(baseline_mae),
    "beats_baseline": bool(beats_baseline),
    "data_type": "Synthetic",
    "selection_metric": "MAE"
}

with open(
    "outputs/best_model_summary.json",
    "w"
) as file:

    json.dump(summary, file, indent=4)


print("\n========== FINAL RESULT ==========")

print("Best candidate:", best_name)
print("Best MAE:", best_mae)
print("Baseline MAE:", round(baseline_mae, 4))

if beats_baseline:
    print("Candidate beats the baseline.")
else:
    print("Candidate does NOT beat the baseline.")

print("\nSaved:")
print("models/best_lmis_candidate.pkl")
print("outputs/model_comparison.csv")
print("outputs/best_model_predictions.csv")
print("outputs/best_model_summary.json")
