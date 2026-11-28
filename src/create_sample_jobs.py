
import pandas as pd
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Synthetic job posting data
jobs = [
    {
        "job_id": "JOB001",
        "company": "TechNova Solutions",
        "job_title": "Python Developer",
        "city": "Indore",
        "sector": "IT",
        "posted_date": "2025-01-10",
        "job_description": "We are looking for a Python Developer with experience in Python, Django, Flask, REST API development, SQL, MongoDB, Git and problem solving."
    },
    {
        "job_id": "JOB002",
        "company": "CloudSphere Technologies",
        "job_title": "Backend Developer",
        "city": "Bengaluru",
        "sector": "IT",
        "posted_date": "2025-01-15",
        "job_description": "Candidate should have strong knowledge of Java, Spring Boot, Microservices, REST API, PostgreSQL, Docker, Kubernetes and cloud computing."
    },
    {
        "job_id": "JOB003",
        "company": "DataWorks India",
        "job_title": "Data Analyst",
        "city": "Pune",
        "sector": "IT",
        "posted_date": "2025-01-20",
        "job_description": "Looking for a Data Analyst skilled in Python, SQL, Excel, Power BI, Tableau, statistics, data visualization and data cleaning."
    },
    {
        "job_id": "JOB004",
        "company": "AI Matrix",
        "job_title": "Machine Learning Engineer",
        "city": "Hyderabad",
        "sector": "IT",
        "posted_date": "2025-02-05",
        "job_description": "Required skills include Python, machine learning, deep learning, TensorFlow, PyTorch, NLP, data preprocessing and model deployment."
    },
    {
        "job_id": "JOB005",
        "company": "WebCraft",
        "job_title": "Frontend Developer",
        "city": "Indore",
        "sector": "IT",
        "posted_date": "2025-02-12",
        "job_description": "Must have experience in HTML, CSS, JavaScript, React, TypeScript, responsive design, REST API integration and Git."
    },
    {
        "job_id": "JOB006",
        "company": "AutoTech Industries",
        "job_title": "Automotive Technician",
        "city": "Pune",
        "sector": "Automotive & EV",
        "posted_date": "2025-01-12",
        "job_description": "Seeking automotive technicians with knowledge of vehicle maintenance, engine diagnostics, electrical systems, automobile repair and safety procedures."
    },
    {
        "job_id": "JOB007",
        "company": "EV Mobility",
        "job_title": "EV Technician",
        "city": "Indore",
        "sector": "Automotive & EV",
        "posted_date": "2025-01-18",
        "job_description": "Candidates should understand electric vehicle maintenance, battery management systems, lithium-ion batteries, EV charging, electrical wiring and diagnostics."
    },
    {
        "job_id": "JOB008",
        "company": "Future Motors",
        "job_title": "Battery Engineer",
        "city": "Bengaluru",
        "sector": "Automotive & EV",
        "posted_date": "2025-02-10",
        "job_description": "Experience required in battery technology, battery management systems, lithium-ion cells, electrical engineering, testing and quality control."
    },
    {
        "job_id": "JOB009",
        "company": "BuildRight Constructions",
        "job_title": "Civil Engineer",
        "city": "Jabalpur",
        "sector": "Construction",
        "posted_date": "2025-01-08",
        "job_description": "Required civil engineer with knowledge of AutoCAD, structural design, construction management, surveying, estimation and project planning."
    },
    {
        "job_id": "JOB010",
        "company": "Urban Infra",
        "job_title": "Site Supervisor",
        "city": "Indore",
        "sector": "Construction",
        "posted_date": "2025-02-03",
        "job_description": "Responsible for site management, construction safety, labour supervision, quality inspection, material management and project execution."
    },
    {
        "job_id": "JOB011",
        "company": "Green Energy Pvt Ltd",
        "job_title": "Solar Technician",
        "city": "Jabalpur",
        "sector": "Renewable Energy",
        "posted_date": "2025-01-14",
        "job_description": "Looking for solar technicians with skills in solar panel installation, photovoltaic systems, electrical wiring, inverter installation and maintenance."
    },
    {
        "job_id": "JOB012",
        "company": "SunPower Systems",
        "job_title": "Renewable Energy Engineer",
        "city": "Hyderabad",
        "sector": "Renewable Energy",
        "posted_date": "2025-02-15",
        "job_description": "Candidates should know solar energy systems, renewable energy technologies, electrical engineering, energy management and system design."
    },
]

# Generate more postings by varying dates and locations
cities = ["Indore", "Jabalpur", "Pune", "Bengaluru", "Hyderabad"]

for i in range(13, 31):
    original = jobs[(i - 13) % 12].copy()
    original["job_id"] = f"JOB{i:03d}"
    original["city"] = cities[(i - 13) % len(cities)]
    original["posted_date"] = f"2025-{((i - 1) % 6) + 1:02d}-{((i * 3) % 25) + 1:02d}"
    original["company"] = f"Sample Employer {i}"
    jobs.append(original)

# Create DataFrame
df = pd.DataFrame(jobs)

# Add synthetic data label
df["data_source"] = "SYNTHETIC"
df["is_synthetic"] = True

# Save CSV
output_path = BASE_DIR / "data" / "synthetic_job_descriptions.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(output_path, index=False)

print("Synthetic job descriptions created successfully!")
print("Total job postings:", len(df))
print("Saved at:", output_path)

print("\nSample records:")
print(df[["job_id", "job_title", "city", "sector"]].head(10))
