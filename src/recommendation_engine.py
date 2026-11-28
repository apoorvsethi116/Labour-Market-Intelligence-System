
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

FORECAST_FILE = OUTPUT_DIR / "six_month_demand_forecast.csv"
GAP_FILE = OUTPUT_DIR / "skill_gap_analysis.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("\nLoading LMIS forecast and skill-gap data...")

forecast_df = pd.read_csv(FORECAST_FILE)
gap_df = pd.read_csv(GAP_FILE)


# --------------------------------------------------
# 3. STANDARDIZE DATA
# --------------------------------------------------

def normalize(series):
    return (
        series.fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )


join_columns = ["city", "sector", "occupation"]

for column in join_columns:
    forecast_df[column] = normalize(forecast_df[column])
    gap_df[column] = normalize(gap_df[column])


forecast_df["predicted_demand"] = pd.to_numeric(
    forecast_df["predicted_demand"],
    errors="coerce"
)

forecast_df["forecast_period"] = pd.to_datetime(
    forecast_df["forecast_period"],
    format="%Y-%m",
    errors="coerce"
)

gap_df["job_posting_count"] = pd.to_numeric(
    gap_df["job_posting_count"],
    errors="coerce"
).fillna(0)


# --------------------------------------------------
# 4. ANALYZE SIX-MONTH FORECAST
# --------------------------------------------------

# Sort first so first and last represent the
# earliest and latest forecast months.

forecast_df = forecast_df.dropna(
    subset=["forecast_period", "predicted_demand"]
)

forecast_df = forecast_df.sort_values("forecast_period")

forecast_summary = (
    forecast_df.groupby(join_columns)
    .agg(
        average_monthly_demand=("predicted_demand", "mean"),
        first_month_demand=("predicted_demand", "first"),
        last_month_demand=("predicted_demand", "last"),
        forecast_months=("forecast_period", "nunique")
    )
    .reset_index()
)

forecast_summary["demand_change"] = (
    forecast_summary["last_month_demand"]
    - forecast_summary["first_month_demand"]
)

forecast_summary["demand_change_percent"] = np.where(
    forecast_summary["first_month_demand"] > 0,
    (
        forecast_summary["demand_change"]
        / forecast_summary["first_month_demand"]
    ) * 100,
    np.nan
)

forecast_summary["demand_trend"] = np.select(
    [
        forecast_summary["demand_change_percent"] > 5,
        forecast_summary["demand_change_percent"] < -5
    ],
    [
        "INCREASING",
        "DECREASING"
    ],
    default="STABLE"
)


# --------------------------------------------------
# 5. SUMMARIZE FOUR-LEVEL SKILL COVERAGE
# --------------------------------------------------

gap_summary = (
    gap_df.groupby(join_columns)
    .agg(
        demanded_skills=("skill", "nunique"),

        exact_occupation_coverage=(
            "coverage_status",
            lambda x: (x == "EXACT OCCUPATION COVERAGE").sum()
        ),

        local_sector_coverage=(
            "coverage_status",
            lambda x: (x == "LOCAL SECTOR COVERAGE").sum()
        ),

        outside_city_coverage=(
            "coverage_status",
            lambda x: (
                x == "SECTOR COVERAGE OUTSIDE CITY"
            ).sum()
        ),

        skills_without_sector_coverage=(
            "coverage_status",
            lambda x: (
                x == "NO SECTOR COURSE COVERAGE"
            ).sum()
        ),

        occupation_alignment_gap_skills=(
            "exact_occupation_courses",
            lambda x: (x == 0).sum()
        ),

        employer_posting_skill_mentions=(
            "job_posting_count",
            "sum"
        )
    )
    .reset_index()
)


# --------------------------------------------------
# 6. COMBINE FORECAST AND SKILL GAP DATA
# --------------------------------------------------

recommendations = forecast_summary.merge(
    gap_summary,
    on=join_columns,
    how="left"
)

count_columns = [
    "demanded_skills",
    "exact_occupation_coverage",
    "local_sector_coverage",
    "outside_city_coverage",
    "skills_without_sector_coverage",
    "occupation_alignment_gap_skills",
    "employer_posting_skill_mentions"
]

recommendations[count_columns] = (
    recommendations[count_columns]
    .fillna(0)
    .astype(int)
)


# --------------------------------------------------
# 7. IDENTIFY RELATIVE DEMAND LEVEL
# --------------------------------------------------

demand_threshold = recommendations[
    "average_monthly_demand"
].quantile(0.75)

recommendations["relative_demand_level"] = np.where(
    recommendations["average_monthly_demand"] >= demand_threshold,
    "HIGHER RELATIVE DEMAND",
    "OTHER DEMAND LEVEL"
)


# --------------------------------------------------
# 8. GENERATE PLANNING RECOMMENDATIONS
# --------------------------------------------------

def generate_recommendation(row):

    messages = []

    # Demand trend

    if row["demand_trend"] == "INCREASING":

        messages.append(
            "Review whether training capacity can support increasing demand."
        )

    elif row["demand_trend"] == "DECREASING":

        messages.append(
            "Review future training intake against the declining forecast."
        )

    # Exact occupation alignment

    if row["occupation_alignment_gap_skills"] > 0:

        messages.append(
            "Review occupation-specific curriculum alignment and training access."
        )

    # Skills with no sector-level course coverage

    if row["skills_without_sector_coverage"] > 0:

        messages.append(
            "Investigate developing or introducing courses for skills without sector coverage."
        )

    # Local sector coverage

    if row["local_sector_coverage"] > 0:

        messages.append(
            "Review whether existing local sector courses can be aligned with this occupation."
        )

    # Outside-city coverage

    if row["outside_city_coverage"] > 0:

        messages.append(
            "Evaluate whether training access can be improved through local provision or inter-city access."
        )

    # Higher relative demand and training gaps

    if (
        row["relative_demand_level"] == "HIGHER RELATIVE DEMAND"
        and (
            row["occupation_alignment_gap_skills"] > 0
            or row["skills_without_sector_coverage"] > 0
        )
    ):

        messages.append(
            "Prioritize this occupation-city combination for further planning review."
        )

    if not messages:

        messages.append(
            "Continue monitoring demand forecasts and existing training coverage."
        )

    return " ".join(messages)


recommendations["planning_recommendation"] = recommendations.apply(
    generate_recommendation,
    axis=1
)


# --------------------------------------------------
# 9. CREATE PLANNING PRIORITY
# --------------------------------------------------

# Priority is a rule-based planning signal.
# It is not an official shortage classification.

recommendations["planning_priority"] = np.select(
    [
        (
            (recommendations["relative_demand_level"] == "HIGHER RELATIVE DEMAND")
            & (recommendations["skills_without_sector_coverage"] > 0)
        ),

        (
            (recommendations["relative_demand_level"] == "HIGHER RELATIVE DEMAND")
            & (recommendations["occupation_alignment_gap_skills"] > 0)
        ),

        (
            recommendations["skills_without_sector_coverage"] > 0
        ),

        (
            recommendations["occupation_alignment_gap_skills"] > 0
        )
    ],
    [
        "HIGH",
        "HIGH",
        "MEDIUM",
        "MEDIUM"
    ],
    default="MONITOR"
)


# --------------------------------------------------
# 10. ADD DATA PROVENANCE
# --------------------------------------------------

recommendations["forecast_source"] = "SYNTHETIC_FORECAST"
recommendations["skill_data_source"] = "SYNTHETIC"
recommendations["is_synthetic"] = True


# --------------------------------------------------
# 11. SORT PLANNING PRIORITIES
# --------------------------------------------------

priority_order = {
    "HIGH": 0,
    "MEDIUM": 1,
    "MONITOR": 2
}

recommendations["priority_sort"] = (
    recommendations["planning_priority"]
    .map(priority_order)
)

recommendations = recommendations.sort_values(
    by=[
        "priority_sort",
        "average_monthly_demand"
    ],
    ascending=[True, False]
)

recommendations = recommendations.drop(
    columns=["priority_sort"]
)


# --------------------------------------------------
# 12. CREATE CITY-WISE SUMMARY
# --------------------------------------------------

city_summary = (
    recommendations.groupby("city")
    .agg(
        occupations_analyzed=("occupation", "nunique"),

        average_forecast_demand=("average_monthly_demand", "mean"),

        increasing_occupations=(
            "demand_trend",
            lambda x: (x == "INCREASING").sum()
        ),

        occupations_with_sector_gaps=(
            "skills_without_sector_coverage",
            lambda x: (x > 0).sum()
        ),

        occupations_with_alignment_gaps=(
            "occupation_alignment_gap_skills",
            lambda x: (x > 0).sum()
        ),

        total_uncovered_skill_combinations=(
            "skills_without_sector_coverage",
            "sum"
        ),

        high_priority_occupations=(
            "planning_priority",
            lambda x: (x == "HIGH").sum()
        )
    )
    .reset_index()
)


# --------------------------------------------------
# 13. CREATE SECTOR-WISE SUMMARY
# --------------------------------------------------

sector_summary = (
    recommendations.groupby("sector")
    .agg(
        occupations_analyzed=("occupation", "nunique"),

        average_forecast_demand=("average_monthly_demand", "mean"),

        increasing_occupations=(
            "demand_trend",
            lambda x: (x == "INCREASING").sum()
        ),

        occupations_with_sector_gaps=(
            "skills_without_sector_coverage",
            lambda x: (x > 0).sum()
        ),

        occupations_with_alignment_gaps=(
            "occupation_alignment_gap_skills",
            lambda x: (x > 0).sum()
        ),

        total_uncovered_skill_combinations=(
            "skills_without_sector_coverage",
            "sum"
        )
    )
    .reset_index()
)


# --------------------------------------------------
# 14. SAVE OUTPUTS
# --------------------------------------------------

recommendations.to_csv(
    OUTPUT_DIR / "lmis_recommendations.csv",
    index=False
)

city_summary.to_csv(
    OUTPUT_DIR / "lmis_city_planning_summary.csv",
    index=False
)

sector_summary.to_csv(
    OUTPUT_DIR / "lmis_sector_planning_summary.csv",
    index=False
)

forecast_summary.to_csv(
    OUTPUT_DIR / "lmis_forecast_summary.csv",
    index=False
)


# --------------------------------------------------
# 15. DISPLAY RESULTS
# --------------------------------------------------

print("\n==========================================")
print("LMIS RECOMMENDATION ENGINE COMPLETED")
print("==========================================")

print("\nTotal occupation-city combinations:")
print(len(recommendations))

print("\nRelative high-demand threshold:")
print(round(demand_threshold, 2))

print("\nDEMAND TREND DISTRIBUTION:")
print(
    recommendations["demand_trend"]
    .value_counts()
    .to_string()
)

print("\nPLANNING PRIORITY DISTRIBUTION:")
print(
    recommendations["planning_priority"]
    .value_counts()
    .to_string()
)

print("\nTOP PLANNING PRIORITIES:")

display_columns = [
    "city",
    "sector",
    "occupation",
    "average_monthly_demand",
    "demand_trend",
    "exact_occupation_coverage",
    "occupation_alignment_gap_skills",
    "skills_without_sector_coverage",
    "planning_priority",
    "planning_recommendation"
]

print(
    recommendations[display_columns]
    .head(15)
    .to_string(index=False)
)

print("\nCITY-WISE PLANNING SUMMARY:")
print(city_summary.to_string(index=False))

print("\nSECTOR-WISE PLANNING SUMMARY:")
print(sector_summary.to_string(index=False))

print("\nAll recommendation reports saved in:", OUTPUT_DIR)

print("\nIMPORTANT: All current results use synthetic data.")
