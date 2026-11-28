
from fastapi import APIRouter, HTTPException, Query
from pathlib import Path
import pandas as pd
import numpy as np

router = APIRouter(tags=["LMIS Dashboard"])

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]
OUTPUT_DIR = BASE_DIR / "outputs"


# --------------------------------------------------
# 1. COMMON DATA FUNCTIONS
# --------------------------------------------------

def load_csv(filename):
    """Load a CSV report from the outputs directory."""

    file_path = OUTPUT_DIR / filename

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Report not found: {filename}. Run the analytics pipeline first."
        )

    try:
        return pd.read_csv(file_path)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not read {filename}: {str(error)}"
        )


def clean_records(df):
    """Convert pandas values into JSON-safe Python values."""

    df = df.replace({np.nan: None})

    # Convert dates and other unsupported values to strings.
    records = df.to_dict(orient="records")

    for record in records:
        for key, value in record.items():
            if isinstance(value, (pd.Timestamp, np.datetime64)):
                record[key] = str(value)

            elif isinstance(value, np.generic):
                record[key] = value.item()

    return records


def apply_filters(
    df,
    city=None,
    sector=None,
    occupation=None
):
    """Apply optional city, sector and occupation filters."""

    filters = {
        "city": city,
        "sector": sector,
        "occupation": occupation
    }

    for column, value in filters.items():

        if value and column in df.columns:

            df = df[
                df[column].astype(str).str.lower()
                == value.strip().lower()
            ]

    return df


# --------------------------------------------------
# 2. FILTER OPTIONS
# --------------------------------------------------

@router.get("/filters")
def get_filters():

    df = load_csv("lmis_recommendations.csv")

    return {
        "cities": sorted(df["city"].dropna().unique().tolist()),
        "sectors": sorted(df["sector"].dropna().unique().tolist()),
        "occupations": sorted(
            df["occupation"].dropna().unique().tolist()
        )
    }


# --------------------------------------------------
# 3. DASHBOARD OVERVIEW
# --------------------------------------------------

@router.get("/dashboard/overview")
def dashboard_overview():

    df = load_csv("lmis_recommendations.csv")

    total_combinations = len(df)

    total_cities = df["city"].nunique()
    total_sectors = df["sector"].nunique()
    total_occupations = df["occupation"].nunique()

    average_demand = df["average_monthly_demand"].mean()

    trend_counts = (
        df["demand_trend"].value_counts().to_dict()
    )

    priority_counts = (
        df["planning_priority"].value_counts().to_dict()
    )

    return {
        "data_type": "SYNTHETIC",
        "total_occupation_city_combinations": int(total_combinations),
        "total_cities": int(total_cities),
        "total_sectors": int(total_sectors),
        "total_occupations": int(total_occupations),
        "average_monthly_demand": round(float(average_demand), 2),
        "demand_trends": trend_counts,
        "planning_priorities": priority_counts
    }


# --------------------------------------------------
# 4. DEMAND FORECASTS
# --------------------------------------------------

@router.get("/forecasts")
def get_forecasts(
    city: str | None = None,
    sector: str | None = None,
    occupation: str | None = None
):

    df = load_csv("six_month_demand_forecast.csv")

    df = apply_filters(
        df,
        city,
        sector,
        occupation
    )

    df = df.sort_values(
        by=["city", "sector", "occupation", "forecast_period"]
    )

    return {
        "count": len(df),
        "data_type": "SYNTHETIC",
        "forecasts": clean_records(df)
    }


# --------------------------------------------------
# 5. CITY-WISE ANALYTICS
# --------------------------------------------------

@router.get("/analytics/cities")
def city_analytics():

    df = load_csv("lmis_city_planning_summary.csv")

    return {
        "count": len(df),
        "data": clean_records(df)
    }


# --------------------------------------------------
# 6. SECTOR-WISE ANALYTICS
# --------------------------------------------------

@router.get("/analytics/sectors")
def sector_analytics():

    df = load_csv("lmis_sector_planning_summary.csv")

    return {
        "count": len(df),
        "data": clean_records(df)
    }


# --------------------------------------------------
# 7. SKILL DEMAND
# --------------------------------------------------

@router.get("/skills/demand")
def skill_demand(
    group_by: str = Query(
        default="overall",
        pattern="^(overall|city|sector|occupation|monthly)$"
    )
):

    files = {
        "overall": "skill_demand_overall.csv",
        "city": "skill_demand_by_city.csv",
        "sector": "skill_demand_by_sector.csv",
        "occupation": "skill_demand_by_occupation.csv",
        "monthly": "skill_demand_monthly.csv"
    }

    df = load_csv(files[group_by])

    return {
        "group_by": group_by,
        "count": len(df),
        "data": clean_records(df)
    }


# --------------------------------------------------
# 8. SKILL-GAP ANALYSIS
# --------------------------------------------------

@router.get("/skill-gaps")
def skill_gaps(
    city: str | None = None,
    sector: str | None = None,
    occupation: str | None = None,
    coverage_status: str | None = None
):

    df = load_csv("skill_gap_analysis.csv")

    df = apply_filters(
        df,
        city,
        sector,
        occupation
    )

    if coverage_status and "coverage_status" in df.columns:

        df = df[
            df["coverage_status"].str.lower()
            == coverage_status.strip().lower()
        ]

    return {
        "count": len(df),
        "data_type": "SYNTHETIC",
        "skill_gaps": clean_records(df)
    }


# --------------------------------------------------
# 9. PLANNING RECOMMENDATIONS
# --------------------------------------------------

@router.get("/recommendations")
def get_recommendations(
    city: str | None = None,
    sector: str | None = None,
    occupation: str | None = None,
    priority: str | None = None
):

    df = load_csv("lmis_recommendations.csv")

    df = apply_filters(
        df,
        city,
        sector,
        occupation
    )

    if priority and "planning_priority" in df.columns:

        df = df[
            df["planning_priority"].str.lower()
            == priority.strip().lower()
        ]

    return {
        "count": len(df),
        "data_type": "SYNTHETIC",
        "recommendations": clean_records(df)
    }
