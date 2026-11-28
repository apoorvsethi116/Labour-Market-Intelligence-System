
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(parents=True, exist_ok=True)

courses = [
    {
        "course_id": "TR001",
        "course_name": "Python Programming and Backend Development",
        "city": "Indore",
        "sector": "IT",
        "occupation": "Backend Developer",
        "covered_skills": "python,django,flask,rest api,sql,git",
        "available_seats": 100,
        "enrolled_students": 85,
        "completed_students": 70
    },
    {
        "course_id": "TR002",
        "course_name": "Full Stack Web Development",
        "city": "Indore",
        "sector": "IT",
        "occupation": "Software Developer",
        "covered_skills": "html,css,javascript,react,node.js,mongodb,rest api",
        "available_seats": 120,
        "enrolled_students": 110,
        "completed_students": 90
    },
    {
        "course_id": "TR003",
        "course_name": "Data Analytics with Python",
        "city": "Pune",
        "sector": "IT",
        "occupation": "Data Analyst",
        "covered_skills": "python,sql,excel,power bi,tableau,statistics,data visualization",
        "available_seats": 80,
        "enrolled_students": 65,
        "completed_students": 55
    },
    {
        "course_id": "TR004",
        "course_name": "Machine Learning Fundamentals",
        "city": "Bengaluru",
        "sector": "IT",
        "occupation": "Machine Learning Engineer",
        "covered_skills": "python,machine learning,deep learning,tensorflow,nlp",
        "available_seats": 60,
        "enrolled_students": 50,
        "completed_students": 40
    },
    {
        "course_id": "TR005",
        "course_name": "Electric Vehicle Maintenance",
        "city": "Indore",
        "sector": "Automotive & EV",
        "occupation": "EV Technician",
        "covered_skills": "battery management systems,lithium-ion batteries,ev charging,electrical wiring,vehicle maintenance",
        "available_seats": 100,
        "enrolled_students": 90,
        "completed_students": 75
    },
    {
        "course_id": "TR006",
        "course_name": "Automotive Repair and Maintenance",
        "city": "Pune",
        "sector": "Automotive & EV",
        "occupation": "Automotive Technician",
        "covered_skills": "vehicle maintenance,engine diagnostics,electrical systems,automobile repair",
        "available_seats": 90,
        "enrolled_students": 75,
        "completed_students": 60
    },
    {
        "course_id": "TR007",
        "course_name": "Civil Construction Technology",
        "city": "Jabalpur",
        "sector": "Construction",
        "occupation": "Civil Engineer",
        "covered_skills": "autocad,structural design,construction management,surveying,estimation",
        "available_seats": 100,
        "enrolled_students": 80,
        "completed_students": 65
    },
    {
        "course_id": "TR008",
        "course_name": "Construction Site Supervision",
        "city": "Indore",
        "sector": "Construction",
        "occupation": "Site Supervisor",
        "covered_skills": "site management,construction safety,labour supervision,quality inspection,material management",
        "available_seats": 70,
        "enrolled_students": 60,
        "completed_students": 48
    },
    {
        "course_id": "TR009",
        "course_name": "Solar Installation Technician",
        "city": "Jabalpur",
        "sector": "Renewable Energy",
        "occupation": "Solar Technician",
        "covered_skills": "solar panel installation,photovoltaic systems,electrical wiring,inverter installation",
        "available_seats": 80,
        "enrolled_students": 70,
        "completed_students": 58
    },
    {
        "course_id": "TR010",
        "course_name": "Renewable Energy Systems",
        "city": "Hyderabad",
        "sector": "Renewable Energy",
        "occupation": "Renewable Energy Engineer",
        "covered_skills": "solar energy systems,renewable energy technologies,electrical systems,energy management,system design",
        "available_seats": 60,
        "enrolled_students": 50,
        "completed_students": 42
    }
]

df = pd.DataFrame(courses)

df["data_source"] = "SYNTHETIC"
df["is_synthetic"] = True

output_file = DATA_DIR / "synthetic_training_courses.csv"

df.to_csv(output_file, index=False)

print("Training dataset created successfully!")
print("Total courses:", len(df))
print("Saved at:", output_file)

print("\nSample training courses:")
print(df[["course_name", "city", "occupation"]].head())
