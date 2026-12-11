
from pathlib import Path
import arff
import pandas as pd

PROJECT_PATH = Path(__file__).resolve().parent.parent

POLISH_FOLDER = PROJECT_PATH / "data" / "polish" / "raw"
IBBI_FOLDER = PROJECT_PATH / "data" / "ibbi" / "raw"


# 1. POLISH TARGET VALIDATION

print("\nPOLISH TARGET VALIDATION")
print("=" * 55)

file_path = POLISH_FOLDER / "3year.arff"

with open(file_path, "r", encoding="utf-8") as file:
    dataset = arff.load(file)

columns = [attribute[0] for attribute in dataset["attributes"]]
df = pd.DataFrame(dataset["data"], columns=columns)

print("Original target data type:", df["class"].dtype)
print("Original target values:", df["class"].unique())

df["class"] = pd.to_numeric(df["class"], errors="coerce")

print("\nCorrected target data type:", df["class"].dtype)
print("\nClass distribution:")
print(df["class"].value_counts(dropna=False))

print("\nBankruptcy percentage:")
print(round((df["class"] == 1).mean() * 100, 2), "%")


# 2. IBBI HEADER VALIDATION

print("\n\nIBBI HEADER VALIDATION")
print("=" * 55)

for file_name in ["IBBI-1.xlsx", "IBBI-2.xlsx"]:

    file_path = IBBI_FOLDER / file_name

    print(f"\nFILE: {file_name}")

    df = pd.read_excel(file_path, header=3)

    print("\nDetected column names:")
    print(df.columns.tolist())

    print("\nFirst 5 records:")
    print(df.head().to_string(index=False))

    print("\nLast 3 records:")
    print(df.tail(3).to_string(index=False))


print("\n\nVALIDATION COMPLETED!")
