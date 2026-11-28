
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib
import os

# ---------------------------------------
# 1. LOAD MODEL AND PREDICTIONS
# ---------------------------------------

model = joblib.load("models/lmis_demand_model.pkl")

df = pd.read_csv("outputs/test_predictions.csv")

os.makedirs("outputs/charts", exist_ok=True)

print("Prediction dataset loaded!")
print(df.head())

# ---------------------------------------
# 2. ACTUAL VS PREDICTED
# ---------------------------------------

plt.figure(figsize=(8, 6))

plt.scatter(
    df["actual_demand"],
    df["predicted_demand"],
    alpha=0.6
)

minimum = min(
    df["actual_demand"].min(),
    df["predicted_demand"].min()
)

maximum = max(
    df["actual_demand"].max(),
    df["predicted_demand"].max()
)

plt.plot(
    [minimum, maximum],
    [minimum, maximum],
    linestyle="--"
)

plt.xlabel("Actual Demand")
plt.ylabel("Predicted Demand")

plt.title("Actual vs Predicted Demand")

plt.tight_layout()

plt.savefig("outputs/charts/actual_vs_predicted.png")

plt.close()

# ---------------------------------------
# 3. PREDICTION ERROR DISTRIBUTION
# ---------------------------------------

df["prediction_error"] = (
    df["actual_demand"] - df["predicted_demand"]
)

plt.figure(figsize=(8, 5))

plt.hist(
    df["prediction_error"],
    bins=30
)

plt.xlabel("Prediction Error")
plt.ylabel("Frequency")

plt.title("Distribution of Prediction Errors")

plt.tight_layout()

plt.savefig("outputs/charts/error_distribution.png")

plt.close()

# ---------------------------------------
# 4. FEATURE IMPORTANCE
# ---------------------------------------

preprocessor = model.named_steps["preprocessor"]

regressor = model.named_steps["regressor"]

feature_names = preprocessor.get_feature_names_out()

importance = regressor.feature_importances_

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importance
})

importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

print("\nTOP 15 IMPORTANT FEATURES:")

print(importance_df.head(15))

plt.figure(figsize=(10, 7))

top_features = importance_df.head(15).sort_values(
    by="Importance"
)

plt.barh(
    top_features["Feature"],
    top_features["Importance"]
)

plt.xlabel("Importance")

plt.title("Top 15 ML Feature Importances")

plt.tight_layout()

plt.savefig("outputs/charts/feature_importance.png")

plt.close()

# ---------------------------------------
# 5. CITY-WISE PREDICTION ANALYSIS
# ---------------------------------------

city_analysis = (
    df.groupby("city")
    [["actual_demand", "predicted_demand"]]
    .mean()
    .round(2)
)

print("\nCITY-WISE DEMAND COMPARISON:")

print(city_analysis)

city_analysis.to_csv(
    "outputs/city_wise_analysis.csv"
)


# ---------------------------------------
# 6. SAMPLE CITY AND OCCUPATION TREND
# ---------------------------------------

# Reconstruct period from year and month
df["period"] = pd.to_datetime(
    df["target_period"]
)

sample = df[
    (df["city"] == "Indore") &
    (df["occupation"] == "Software Developer")
].copy()

sample = sample.sort_values("period")

plt.figure(figsize=(11, 5))

plt.plot(
    sample["period"],
    sample["actual_demand"],
    marker="o",
    label="Actual Demand"
)

plt.plot(
    sample["period"],
    sample["predicted_demand"],
    marker="o",
    label="Predicted Demand"
)

plt.xlabel("Month")
plt.ylabel("Demand Proxy")

plt.title("Indore - Software Developer Demand")

plt.xticks(rotation=45)

plt.legend()
plt.tight_layout()

plt.savefig(
    "outputs/charts/indore_software_demand.png"
)

plt.close()

print("\nAnalysis completed!")
print("Charts saved in outputs/charts/")
