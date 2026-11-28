
import pandas as pd
import numpy as np
import joblib
import json
import os

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# ------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------

df = pd.read_csv("data/synthetic_lmis_panel.csv")

print("Dataset loaded:", df.shape)

# Remove records without next-month target
df = df.dropna(subset=["target_demand_next_month"]).copy()

# ------------------------------------------------
# 2. SELECT FEATURES AND TARGET
# ------------------------------------------------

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

# ------------------------------------------------
# 3. TEMPORAL TRAIN-TEST SPLIT
# ------------------------------------------------

# Train on 2024 data, test on 2025 data
train_mask = df["period"] <= "2024-12"

X_train = X[train_mask]
y_train = y[train_mask]

X_test = X[~train_mask]
y_test = y[~train_mask]

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

# ------------------------------------------------
# 4. PREPROCESSING
# ------------------------------------------------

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

# ------------------------------------------------
# 5. CREATE RANDOM FOREST MODEL
# ------------------------------------------------

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "regressor",
            RandomForestRegressor(
                n_estimators=200,
                max_depth=10,
                random_state=42,
                min_samples_leaf=2
            )
        )
    ]
)

# ------------------------------------------------
# 6. TRAIN MODEL
# ------------------------------------------------

print("\nTraining model...")

model.fit(X_train, y_train)

print("Model training completed!")

# ------------------------------------------------
# 7. PREDICTIONS
# ------------------------------------------------

predictions = model.predict(X_test)

# ------------------------------------------------
# 8. MODEL EVALUATION
# ------------------------------------------------

mae = mean_absolute_error(y_test, predictions)

rmse = np.sqrt(
    mean_squared_error(y_test, predictions)
)

r2 = r2_score(y_test, predictions)

# Baseline: predict next month using current demand
baseline_predictions = X_test["job_posting_demand_proxy"]

baseline_mae = mean_absolute_error(
    y_test,
    baseline_predictions
)

print("\n========== MODEL RESULTS ==========")

print("Random Forest MAE:", round(mae, 2))
print("Random Forest RMSE:", round(rmse, 2))
print("Random Forest R2:", round(r2, 4))

print("\nBaseline MAE:", round(baseline_mae, 2))

# ------------------------------------------------
# 9. SAVE MODEL
# ------------------------------------------------

os.makedirs("models", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

joblib.dump(model, "models/lmis_demand_model.pkl")

# Save predictions
results = X_test.copy()

# Actual and predicted next-month demand
results["actual_demand"] = y_test.values
results["predicted_demand"] = predictions

# Correct target month
results["target_period"] = (
    df.loc[X_test.index, "target_period"].values
)

results.to_csv(
    "outputs/test_predictions.csv",
    index=False
)

# Save metrics
metrics = {
    "model": "Random Forest Regressor",
    "data_type": "Synthetic",
    "train_records": len(X_train),
    "test_records": len(X_test),
    "mae": float(mae),
    "rmse": float(rmse),
    "r2_score": float(r2),
    "baseline_mae": float(baseline_mae)
}

with open("outputs/model_metrics.json", "w") as f:
    json.dump(metrics, f, indent=4)

print("\nModel saved successfully!")
print("Location: models/lmis_demand_model.pkl")
print("Predictions: outputs/test_predictions.csv")
print("Metrics: outputs/model_metrics.json")
