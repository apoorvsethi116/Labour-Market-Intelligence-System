
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

files = {
    "Historical Dataset": (
        BASE_DIR / "data" / "synthetic_lmis_panel.csv",
        "occupation"
    ),
    "NLP Processed Jobs": (
        BASE_DIR / "outputs" / "nlp_processed_jobs.csv",
        "mapped_occupation"
    ),
    "Demand Forecast": (
        BASE_DIR / "outputs" / "six_month_demand_forecast.csv",
        "occupation"
    )
}

for name, (file_path, column) in files.items():

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    df = pd.read_csv(file_path)

    occupations = sorted(
        df[column].dropna().astype(str).unique().tolist()
    )

    print("Total unique occupations:", len(occupations))

    for occupation in occupations:
        print("-", occupation)
