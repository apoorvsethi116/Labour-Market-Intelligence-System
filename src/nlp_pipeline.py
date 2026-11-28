
import pandas as pd
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

INPUT_FILE = DATA_DIR / "synthetic_job_descriptions.csv"
TAXONOMY_FILE = DATA_DIR / "occupation_taxonomy.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD MASTER TAXONOMY
# --------------------------------------------------

print("\nLoading master occupation taxonomy...")

taxonomy_df = pd.read_csv(TAXONOMY_FILE)

occupation_names = taxonomy_df["occupation"].tolist()
occupation_profiles = taxonomy_df["skills"].fillna("").tolist()

vectorizer = TfidfVectorizer(
    stop_words="english",
    ngram_range=(1, 2)
)

occupation_vectors = vectorizer.fit_transform(
    occupation_profiles
)


# --------------------------------------------------
# 3. SKILL DICTIONARY
# --------------------------------------------------

# Skills from the master taxonomy are included automatically.

skill_aliases = {
    "vehicle maintenance": ["vehicle maintenance"],
    "engine diagnostics": ["engine diagnostics"],
    "electrical systems": ["electrical systems"],
    "automobile repair": ["automobile repair"],
    "battery management systems": ["battery management systems", "bms"],
    "lithium-ion batteries": ["lithium-ion batteries", "lithium ion batteries"],
    "battery technology": ["battery technology"],
    "electrical wiring": ["electrical wiring"],
    "quality control": ["quality control"],
    "ev charging": ["ev charging", "electric vehicle charging"],
    "diagnostics": ["diagnostics"],
    "bricklaying": ["bricklaying"],
    "masonry": ["masonry"],
    "concrete mixing": ["concrete mixing"],
    "construction safety": ["construction safety"],
    "material handling": ["material handling"],
    "electrical installation": ["electrical installation"],
    "circuit testing": ["circuit testing"],
    "electrical safety": ["electrical safety"],
    "maintenance": ["maintenance"],
    "formwork": ["formwork"],
    "shuttering": ["shuttering"],
    "carpentry": ["carpentry"],
    "concrete construction": ["concrete construction"],
    "cloud computing": ["cloud computing"],
    "linux": ["linux"],
    "networking": ["networking"],
    "aws": ["aws", "amazon web services"],
    "docker": ["docker"],
    "troubleshooting": ["troubleshooting"],
    "python": ["python"],
    "sql": ["sql"],
    "excel": ["excel", "ms excel"],
    "power bi": ["power bi"],
    "tableau": ["tableau"],
    "statistics": ["statistics"],
    "data visualization": ["data visualization"],
    "data cleaning": ["data cleaning"],
    "java": ["java"],
    "javascript": ["javascript"],
    "git": ["git", "github"],
    "rest api": ["rest api", "restful api"],
    "software development": ["software development"],
    "solar panel maintenance": ["solar panel maintenance"],
    "photovoltaic systems": ["photovoltaic systems", "pv systems"],
    "inverter maintenance": ["inverter maintenance"],
    "solar panel installation": ["solar panel installation"],
    "inverter installation": ["inverter installation"],
    "solar energy systems": ["solar energy systems"],
    "wind turbine maintenance": ["wind turbine maintenance"],
    "mechanical systems": ["mechanical systems"],
    "safety inspection": ["safety inspection"],
    "preventive maintenance": ["preventive maintenance"]
}

# Add every skill from the master taxonomy.
# This prevents a taxonomy skill from being missed
# simply because it was not separately listed above.

for skills_text in taxonomy_df["skills"].fillna(""):

    for skill in skills_text.split(","):

        skill = skill.strip().lower()

        if skill and skill not in skill_aliases:
            skill_aliases[skill] = [skill]


# --------------------------------------------------
# 4. SKILL EXTRACTION
# --------------------------------------------------

def extract_skills(description):

    text = str(description).lower()
    found_skills = []

    for skill, aliases in skill_aliases.items():

        for alias in aliases:

            pattern = (
                r"(?<!\w)"
                + re.escape(alias.lower())
                + r"(?!\w)"
            )

            if re.search(pattern, text):
                found_skills.append(skill)
                break

    return sorted(set(found_skills))


# --------------------------------------------------
# 5. OCCUPATION MAPPING
# --------------------------------------------------

def map_occupation(job_title, job_description):

    # First use exact occupation matching.
    for occupation in occupation_names:

        if str(job_title).strip().lower() == occupation.lower():

            return occupation, 1.0, "EXACT_TITLE_MATCH"

    # Otherwise use TF-IDF similarity.
    job_text = f"{job_title} {job_description}"

    job_vector = vectorizer.transform([job_text])

    similarities = cosine_similarity(
        job_vector,
        occupation_vectors
    )[0]

    best_index = similarities.argmax()

    best_score = float(similarities[best_index])

    if best_score < 0.10:
        return "UNMAPPED", round(best_score, 4), "LOW_SIMILARITY"

    return (
        occupation_names[best_index],
        round(best_score, 4),
        "TFIDF_MATCH"
    )


# --------------------------------------------------
# 6. LOAD JOB POSTINGS
# --------------------------------------------------

print("Loading synthetic job descriptions...")

df = pd.read_csv(INPUT_FILE)

df["posted_date"] = pd.to_datetime(
    df["posted_date"],
    errors="coerce"
)

df["job_description"] = (
    df["job_description"].fillna("")
)

# Use taxonomy as the source of truth for sector.
sector_mapping = dict(
    zip(
        taxonomy_df["occupation"],
        taxonomy_df["sector"]
    )
)


# --------------------------------------------------
# 7. PROCESS JOB POSTINGS
# --------------------------------------------------

print("Extracting skills...")

df["extracted_skills"] = df[
    "job_description"
].apply(extract_skills)

df["number_of_skills"] = df[
    "extracted_skills"
].apply(len)

print("Mapping occupations...")

mapping_results = df.apply(
    lambda row: map_occupation(
        row["job_title"],
        row["job_description"]
    ),
    axis=1
)

df["mapped_occupation"] = [
    result[0] for result in mapping_results
]

df["occupation_similarity"] = [
    result[1] for result in mapping_results
]

df["mapping_method"] = [
    result[2] for result in mapping_results
]

# Standardize occupation and sector.
df["occupation"] = df["mapped_occupation"]

df["sector"] = df["occupation"].map(
    sector_mapping
).fillna("UNMAPPED")

df["extracted_skills_text"] = df[
    "extracted_skills"
].apply(lambda x: ", ".join(x))

df["posting_month"] = (
    df["posted_date"].dt.to_period("M").astype(str)
)


# --------------------------------------------------
# 8. SAVE PROCESSED JOBS
# --------------------------------------------------

df.to_csv(
    OUTPUT_DIR / "nlp_processed_jobs.csv",
    index=False
)


# --------------------------------------------------
# 9. CREATE INDIVIDUAL SKILL RECORDS
# --------------------------------------------------

skill_records = []

for _, row in df.iterrows():

    for skill in row["extracted_skills"]:

        skill_records.append({
            "job_id": row["job_id"],
            "skill": skill,
            "city": row["city"],
            "sector": row["sector"],
            "occupation": row["occupation"],
            "posting_month": row["posting_month"],
            "data_source": row["data_source"],
            "is_synthetic": row["is_synthetic"]
        })

skill_df = pd.DataFrame(skill_records)


# --------------------------------------------------
# 10. AGGREGATE SKILL DEMAND
# --------------------------------------------------

if not skill_df.empty:

    overall_demand = (
        skill_df.groupby("skill")
        .agg(
            job_posting_count=("job_id", "nunique")
        )
        .reset_index()
        .sort_values(
            "job_posting_count",
            ascending=False
        )
    )

    city_demand = (
        skill_df.groupby(["city", "skill"])
        .agg(
            job_posting_count=("job_id", "nunique")
        )
        .reset_index()
    )

    sector_demand = (
        skill_df.groupby(["sector", "skill"])
        .agg(
            job_posting_count=("job_id", "nunique")
        )
        .reset_index()
    )

    occupation_demand = (
        skill_df.groupby(["occupation", "skill"])
        .agg(
            job_posting_count=("job_id", "nunique")
        )
        .reset_index()
    )

    monthly_demand = (
        skill_df.groupby(["posting_month", "skill"])
        .agg(
            job_posting_count=("job_id", "nunique")
        )
        .reset_index()
    )

else:

    overall_demand = pd.DataFrame()
    city_demand = pd.DataFrame()
    sector_demand = pd.DataFrame()
    occupation_demand = pd.DataFrame()
    monthly_demand = pd.DataFrame()


# --------------------------------------------------
# 11. SAVE ALL REPORTS
# --------------------------------------------------

skill_df.to_csv(
    OUTPUT_DIR / "extracted_skill_records.csv",
    index=False
)

overall_demand.to_csv(
    OUTPUT_DIR / "skill_demand_overall.csv",
    index=False
)

city_demand.to_csv(
    OUTPUT_DIR / "skill_demand_by_city.csv",
    index=False
)

sector_demand.to_csv(
    OUTPUT_DIR / "skill_demand_by_sector.csv",
    index=False
)

occupation_demand.to_csv(
    OUTPUT_DIR / "skill_demand_by_occupation.csv",
    index=False
)

monthly_demand.to_csv(
    OUTPUT_DIR / "skill_demand_monthly.csv",
    index=False
)


# --------------------------------------------------
# 12. VALIDATION
# --------------------------------------------------

print("\n==========================================")
print("ALIGNED LMIS NLP PIPELINE COMPLETED")
print("==========================================")

print("\nTotal job postings:", len(df))

print(
    "Total extracted skill records:",
    len(skill_df)
)

print(
    "\nSuccessfully mapped occupations:",
    (df["mapped_occupation"] != "UNMAPPED").sum()
)

print(
    "\nUnmapped postings:",
    (df["mapped_occupation"] == "UNMAPPED").sum()
)

print("\nOccupation distribution:")

print(
    df["mapped_occupation"]
    .value_counts()
    .to_string()
)

print("\nSample extracted skills:")

print(
    df[
        [
            "job_title",
            "mapped_occupation",
            "mapping_method",
            "extracted_skills_text"
        ]
    ].head(12).to_string(index=False)
)

print("\nTOP 10 SKILLS:")

if not overall_demand.empty:
    print(overall_demand.head(10).to_string(index=False))

print("\nAll NLP reports saved in:", OUTPUT_DIR)
