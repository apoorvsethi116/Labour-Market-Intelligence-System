
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 1. MASTER OCCUPATION TAXONOMY
# --------------------------------------------------

taxonomy = [
    {
        "occupation": "Automotive Technician",
        "sector": "Automotive & EV",
        "skills": "vehicle maintenance,engine diagnostics,electrical systems,automobile repair,testing"
    },
    {
        "occupation": "Battery Systems Technician",
        "sector": "Automotive & EV",
        "skills": "battery management systems,lithium-ion batteries,battery technology,electrical wiring,testing,quality control"
    },
    {
        "occupation": "EV Service Technician",
        "sector": "Automotive & EV",
        "skills": "ev charging,electrical wiring,vehicle maintenance,battery management systems,diagnostics"
    },
    {
        "occupation": "Assistant Mason",
        "sector": "Construction",
        "skills": "bricklaying,masonry,concrete mixing,construction safety,material handling"
    },
    {
        "occupation": "Electrician",
        "sector": "Construction",
        "skills": "electrical wiring,electrical installation,circuit testing,electrical safety,maintenance"
    },
    {
        "occupation": "Shuttering Carpenter",
        "sector": "Construction",
        "skills": "formwork,shuttering,carpentry,concrete construction,construction safety"
    },
    {
        "occupation": "Cloud Support Associate",
        "sector": "IT",
        "skills": "cloud computing,linux,networking,aws,docker,troubleshooting,python"
    },
    {
        "occupation": "Data Analyst",
        "sector": "IT",
        "skills": "python,sql,excel,power bi,tableau,statistics,data visualization,data cleaning"
    },
    {
        "occupation": "Software Developer",
        "sector": "IT",
        "skills": "java,python,javascript,git,rest api,sql,software development"
    },
    {
        "occupation": "Solar O&M Technician",
        "sector": "Renewable Energy",
        "skills": "solar panel maintenance,photovoltaic systems,electrical wiring,inverter maintenance,testing"
    },
    {
        "occupation": "Solar PV Installer",
        "sector": "Renewable Energy",
        "skills": "solar panel installation,photovoltaic systems,electrical wiring,inverter installation,solar energy systems"
    },
    {
        "occupation": "Wind Turbine Technician",
        "sector": "Renewable Energy",
        "skills": "wind turbine maintenance,mechanical systems,electrical systems,safety inspection,preventive maintenance"
    }
]

taxonomy_df = pd.DataFrame(taxonomy)

taxonomy_df["occupation_id"] = [
    f"OCC{i:03d}" for i in range(1, len(taxonomy_df) + 1)
]

taxonomy_df["data_source"] = "SYNTHETIC"
taxonomy_df["is_synthetic"] = True

taxonomy_df = taxonomy_df[
    ["occupation_id", "occupation", "sector", "skills",
     "data_source", "is_synthetic"]
]

taxonomy_df.to_csv(
    DATA_DIR / "occupation_taxonomy.csv",
    index=False
)


# --------------------------------------------------
# 2. SYNTHETIC JOB DESCRIPTIONS
# --------------------------------------------------

job_templates = {
    "Automotive Technician":
        "We require an Automotive Technician experienced in vehicle maintenance, engine diagnostics, electrical systems, automobile repair and testing.",

    "Battery Systems Technician":
        "We are hiring a Battery Systems Technician with knowledge of battery management systems, lithium-ion batteries, battery technology, electrical wiring and quality control.",

    "EV Service Technician":
        "Looking for an EV Service Technician skilled in EV charging, electrical wiring, vehicle maintenance, battery management systems and diagnostics.",

    "Assistant Mason":
        "We need an Assistant Mason with practical knowledge of bricklaying, masonry, concrete mixing, construction safety and material handling.",

    "Electrician":
        "Seeking an Electrician experienced in electrical wiring, electrical installation, circuit testing, electrical safety and maintenance.",

    "Shuttering Carpenter":
        "Hiring a Shuttering Carpenter with knowledge of formwork, shuttering, carpentry, concrete construction and construction safety.",

    "Cloud Support Associate":
        "Looking for a Cloud Support Associate skilled in cloud computing, Linux, networking, AWS, Docker, troubleshooting and Python.",

    "Data Analyst":
        "We require a Data Analyst with experience in Python, SQL, Excel, Power BI, Tableau, statistics, data visualization and data cleaning.",

    "Software Developer":
        "Hiring a Software Developer with skills in Java, Python, JavaScript, Git, REST API, SQL and software development.",

    "Solar O&M Technician":
        "Seeking a Solar O&M Technician experienced in solar panel maintenance, photovoltaic systems, electrical wiring, inverter maintenance and testing.",

    "Solar PV Installer":
        "We require a Solar PV Installer with knowledge of solar panel installation, photovoltaic systems, electrical wiring, inverter installation and solar energy systems.",

    "Wind Turbine Technician":
        "Looking for a Wind Turbine Technician skilled in wind turbine maintenance, mechanical systems, electrical systems, safety inspection and preventive maintenance."
}

cities = [
    "Indore",
    "Jabalpur",
    "Pune",
    "Bengaluru",
    "Hyderabad"
]

jobs = []

job_number = 1

for occupation_data in taxonomy:

    occupation = occupation_data["occupation"]
    sector = occupation_data["sector"]

    # Generate three postings for every occupation
    for posting_number in range(3):

        city = cities[
            (job_number + posting_number - 1) % len(cities)
        ]

        jobs.append({
            "job_id": f"JOB{job_number:03d}",
            "company": f"Sample Employer {job_number}",
            "job_title": occupation,
            "occupation": occupation,
            "city": city,
            "sector": sector,
            "posted_date": pd.Timestamp("2025-01-01")
                + pd.DateOffset(months=(job_number + posting_number) % 6),
            "job_description": job_templates[occupation],
            "data_source": "SYNTHETIC",
            "is_synthetic": True
        })

        job_number += 1

jobs_df = pd.DataFrame(jobs)

jobs_df.to_csv(
    DATA_DIR / "synthetic_job_descriptions.csv",
    index=False
)


# --------------------------------------------------
# 3. SYNTHETIC TRAINING COURSES
# --------------------------------------------------

training_courses = []

course_number = 1

for occupation_data in taxonomy:

    occupation = occupation_data["occupation"]
    sector = occupation_data["sector"]

    skills = occupation_data["skills"]

    city = cities[(course_number - 1) % len(cities)]

    training_courses.append({
        "course_id": f"TR{course_number:03d}",
        "course_name": f"{occupation} Training Programme",
        "city": city,
        "sector": sector,
        "occupation": occupation,
        "covered_skills": skills,
        "available_seats": 80 + (course_number * 5),
        "enrolled_students": 60 + (course_number * 3),
        "completed_students": 45 + (course_number * 2),
        "data_source": "SYNTHETIC",
        "is_synthetic": True
    })

    course_number += 1

training_df = pd.DataFrame(training_courses)

training_df.to_csv(
    DATA_DIR / "synthetic_training_courses.csv",
    index=False
)


# --------------------------------------------------
# 4. VALIDATION
# --------------------------------------------------

print("\n========================================")
print("ALIGNED LMIS DATASETS CREATED")
print("========================================")

print("\nMaster occupations:", len(taxonomy_df))
print("Sectors:", taxonomy_df["sector"].nunique())
print("Job postings:", len(jobs_df))
print("Training courses:", len(training_df))

print("\nOccupation distribution in job postings:")

print(
    jobs_df.groupby("occupation")
    .size()
    .to_string()
)

print("\nOccupation distribution in training courses:")

print(
    training_df.groupby("occupation")
    .size()
    .to_string()
)

print("\nGenerated files:")
print("data/occupation_taxonomy.csv")
print("data/synthetic_job_descriptions.csv")
print("data/synthetic_training_courses.csv")

print("\nAll generated records are SYNTHETIC.")
