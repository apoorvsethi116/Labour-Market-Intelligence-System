
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(
    BASE_DIR / "data" / "synthetic_lmis_panel.csv"
)

print("\nOCCUPATION AND SECTOR MAPPING")
print("=" * 65)

mapping = (
    df.groupby(["occupation", "sector"])
    .size()
    .reset_index(name="records")
    .sort_values(["sector", "occupation"])
)

for sector, group in mapping.groupby("sector"):

    print(f"\nSECTOR: {sector.upper()}")
    print("-" * 50)

    for _, row in group.iterrows():
        print(f"{row['occupation']} ({row['records']} records)")

print("\nTOTAL OCCUPATIONS:", df["occupation"].nunique())
print("TOTAL SECTORS:", df["sector"].nunique())
