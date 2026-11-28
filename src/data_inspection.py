
import pandas as pd

# Load dataset
df = pd.read_csv("data/synthetic_lmis_panel.csv")

# Basic information
print("\nDATASET SHAPE:")
print(df.shape)

print("\nFIRST 5 RECORDS:")
print(df.head())

print("\nDATASET INFORMATION:")
df.info()

print("\nMISSING VALUES:")
print(df.isnull().sum())

print("\nCITY DISTRIBUTION:")
print(df["city"].value_counts())

print("\nSECTOR DISTRIBUTION:")
print(df["sector"].value_counts())

print("\nOCCUPATION DISTRIBUTION:")
print(df["occupation"].value_counts())

print("\nSTATISTICAL SUMMARY:")
print(df.describe())
