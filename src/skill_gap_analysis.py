
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DEMAND_FILE = OUTPUT_DIR / "extracted_skill_records.csv"
TRAINING_FILE = DATA_DIR / "synthetic_training_courses.csv"


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("\nLoading employer demand and training data...")

demand_df = pd.read_csv(DEMAND_FILE)
training_df = pd.read_csv(TRAINING_FILE)


def normalize(series):
    return (
        series.fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )


for column in ["city", "sector", "occupation", "skill"]:
    demand_df[column] = normalize(demand_df[column])

for column in ["city", "sector", "occupation"]:
    training_df[column] = normalize(training_df[column])

training_df["covered_skills"] = normalize(
    training_df["covered_skills"]
)


# --------------------------------------------------
# 3. EXPAND COURSE SKILLS
# --------------------------------------------------

course_records = []

for _, course in training_df.iterrows():

    skills = set(
        skill.strip()
        for skill in course["covered_skills"].split(",")
        if skill.strip()
    )

    for skill in skills:

        course_records.append({
            "course_id": course["course_id"],
            "course_name": course["course_name"],
            "city": course["city"],
            "sector": course["sector"],
            "occupation": course["occupation"],
            "skill": skill,
            "available_seats": course["available_seats"],
            "enrolled_students": course["enrolled_students"],
            "completed_students": course["completed_students"]
        })

course_skills = pd.DataFrame(course_records)


# --------------------------------------------------
# 4. AGGREGATE EMPLOYER DEMAND
# --------------------------------------------------

demand = (
    demand_df.groupby(
        ["city", "sector", "occupation", "skill"]
    )
    .agg(
        job_posting_count=("job_id", "nunique")
    )
    .reset_index()
)


# --------------------------------------------------
# 5. CREATE FOUR COVERAGE LOOKUPS
# --------------------------------------------------

# A. Exact occupation coverage:
# Same city + sector + occupation + skill

exact_coverage = (
    course_skills.groupby(
        ["city", "sector", "occupation", "skill"]
    )
    .agg(
        exact_occupation_courses=("course_id", "nunique"),
        exact_occupation_seats=("available_seats", "sum")
    )
    .reset_index()
)


# B. Local sector coverage:
# Same city + sector + skill

local_coverage = (
    course_skills.groupby(["city", "sector", "skill"])
    .agg(
        local_sector_courses=("course_id", "nunique"),
        local_sector_seats=("available_seats", "sum")
    )
    .reset_index()
)


# C. Sector-wide coverage:
# Same sector + skill, any city

sector_coverage = (
    course_skills.groupby(["sector", "skill"])
    .agg(
        sector_courses=("course_id", "nunique")
    )
    .reset_index()
)


# D. Occupation alignment:
# Same occupation + skill, any city

occupation_coverage = (
    course_skills.groupby(["occupation", "skill"])
    .agg(
        occupation_courses=("course_id", "nunique")
    )
    .reset_index()
)


# --------------------------------------------------
# 6. MERGE COVERAGE WITH DEMAND
# --------------------------------------------------

result = demand.merge(
    exact_coverage,
    on=["city", "sector", "occupation", "skill"],
    how="left"
)

result = result.merge(
    local_coverage,
    on=["city", "sector", "skill"],
    how="left"
)

result = result.merge(
    sector_coverage,
    on=["sector", "skill"],
    how="left"
)

result = result.merge(
    occupation_coverage,
    on=["occupation", "skill"],
    how="left"
)


coverage_columns = [
    "exact_occupation_courses",
    "exact_occupation_seats",
    "local_sector_courses",
    "local_sector_seats",
    "sector_courses",
    "occupation_courses"
]

result[coverage_columns] = (
    result[coverage_columns]
    .fillna(0)
    .astype(int)
)


# --------------------------------------------------
# 7. CLASSIFY COVERAGE
# --------------------------------------------------

def classify_coverage(row):

    if row["exact_occupation_courses"] > 0:
        return "EXACT OCCUPATION COVERAGE"

    elif row["local_sector_courses"] > 0:
        return "LOCAL SECTOR COVERAGE"

    elif row["sector_courses"] > 0:
        return "SECTOR COVERAGE OUTSIDE CITY"

    else:
        return "NO SECTOR COURSE COVERAGE"


result["coverage_status"] = result.apply(
    classify_coverage,
    axis=1
)


# --------------------------------------------------
# 8. PLANNING RECOMMENDATIONS
# --------------------------------------------------

def recommend(row):

    if row["coverage_status"] == "EXACT OCCUPATION COVERAGE":

        return (
            "Review existing occupation-specific course capacity "
            "and curriculum alignment."
        )

    elif row["coverage_status"] == "LOCAL SECTOR COVERAGE":

        if row["occupation_courses"] > 0:
            return (
                "An occupation-aligned course exists elsewhere. "
                "Review local access and course availability."
            )

        return (
            "Local sector courses exist, but occupation alignment "
            "needs review."
        )

    elif row["coverage_status"] == "SECTOR COVERAGE OUTSIDE CITY":

        if row["occupation_courses"] > 0:
            return (
                "Review access to occupation-aligned training "
                "available in other cities."
            )

        return (
            "Review whether local training provision should be "
            "expanded for this skill."
        )

    return (
        "Investigate whether a suitable sector-specific "
        "training course needs to be developed."
    )


result["planning_recommendation"] = result.apply(
    recommend,
    axis=1
)

result["data_source"] = "SYNTHETIC"
result["is_synthetic"] = True


# --------------------------------------------------
# 9. CITY-WISE SUMMARY
# --------------------------------------------------

city_summary = (
    result.groupby("city")
    .agg(
        demanded_skill_combinations=("skill", "count"),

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
            lambda x: (x == "SECTOR COVERAGE OUTSIDE CITY").sum()
        ),

        no_sector_coverage=(
            "coverage_status",
            lambda x: (x == "NO SECTOR COURSE COVERAGE").sum()
        )
    )
    .reset_index()
)


# --------------------------------------------------
# 10. SECTOR-WISE SUMMARY
# --------------------------------------------------

sector_summary = (
    result.groupby("sector")
    .agg(
        demanded_skill_combinations=("skill", "count"),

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
            lambda x: (x == "SECTOR COVERAGE OUTSIDE CITY").sum()
        ),

        no_sector_coverage=(
            "coverage_status",
            lambda x: (x == "NO SECTOR COURSE COVERAGE").sum()
        )
    )
    .reset_index()
)


# --------------------------------------------------
# 11. POTENTIAL TRAINING GAPS
# --------------------------------------------------

# Skills with no matching course anywhere in their sector

potential_gaps = result[
    result["coverage_status"] == "NO SECTOR COURSE COVERAGE"
].copy()

potential_gaps = potential_gaps.sort_values(
    "job_posting_count",
    ascending=False
)


# Skills without an exact occupation-aligned course
occupation_alignment_gaps = result[
    result["exact_occupation_courses"] == 0
].copy()

occupation_alignment_gaps = occupation_alignment_gaps.sort_values(
    "job_posting_count",
    ascending=False
)


# --------------------------------------------------
# 12. SAVE REPORTS
# --------------------------------------------------

result.to_csv(
    OUTPUT_DIR / "skill_gap_analysis.csv",
    index=False
)

potential_gaps.to_csv(
    OUTPUT_DIR / "potential_training_gaps.csv",
    index=False
)

occupation_alignment_gaps.to_csv(
    OUTPUT_DIR / "occupation_alignment_gaps.csv",
    index=False
)

city_summary.to_csv(
    OUTPUT_DIR / "city_skill_gap_summary.csv",
    index=False
)

sector_summary.to_csv(
    OUTPUT_DIR / "sector_skill_gap_summary.csv",
    index=False
)


# --------------------------------------------------
# 13. DISPLAY RESULTS
# --------------------------------------------------

print("\n==========================================")
print("LMIS FOUR-LEVEL SKILL GAP ANALYSIS")
print("==========================================")

print("\nTotal demanded skill combinations:", len(result))

print("\nCoverage classification:")

print(
    result["coverage_status"]
    .value_counts()
    .to_string()
)

print("\nCITY-WISE SUMMARY:")
print(city_summary.to_string(index=False))

print("\nSECTOR-WISE SUMMARY:")
print(sector_summary.to_string(index=False))

print("\nTOP POTENTIAL SECTOR GAPS:")

if not potential_gaps.empty:

    print(
        potential_gaps[
            [
                "city",
                "sector",
                "occupation",
                "skill",
                "job_posting_count",
                "planning_recommendation"
            ]
        ].head(15).to_string(index=False)
    )
else:
    print("No sector-level training gaps found.")

print("\nTOP OCCUPATION ALIGNMENT GAPS:")

print(
    occupation_alignment_gaps[
        [
            "city",
            "sector",
            "occupation",
            "skill",
            "occupation_courses",
            "planning_recommendation"
        ]
    ].head(10).to_string(index=False)
)

print("\nAll reports saved in:", OUTPUT_DIR)
print("\nIMPORTANT: All current results use synthetic data.")
