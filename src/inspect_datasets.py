
from pathlib import Path
import arff
import pandas as pd
import numpy as np

PROJECT_PATH = Path(__file__).resolve().parent.parent

POLISH_FOLDER = PROJECT_PATH / "data" / "polish" / "raw"
IBBI_FOLDER = PROJECT_PATH / "data" / "ibbi" / "raw"


# 1. POLISH DATASETS

print("\nPOLISH DATASET DETAILED INSPECTION")
print("=" * 60)

for file_path in sorted(POLISH_FOLDER.glob("*.arff")):

    print(f"\nFILE: {file_path.name}")

    with open(file_path, "r", encoding="utf-8") as file:
        dataset = arff.load(file)

    columns = [attribute[0] for attribute in dataset["attributes"]]
    df = pd.DataFrame(dataset["data"], columns=columns)

    print("Shape:", df.shape)
    print("\nClass distribution:")
    print(df["class"].value_counts())

    print("\nBankruptcy percentage:")
    print(round((df["class"] == 1).mean() * 100, 2), "%")

    print("\nMissing values by column (Top 15):")
    missing = df.isnull().sum().sort_values(ascending=False)
    print(missing.head(15))

    numeric_df = df.select_dtypes(include=np.number)
    infinite_count = np.isinf(numeric_df).sum().sum()
    print("\nInfinite values:", infinite_count)


# 2. IBBI DATASETS

print("\n\nIBBI DATASET DETAILED INSPECTION")
print("=" * 60)

for file_path in sorted(IBBI_FOLDER.glob("*.xlsx")):

    print(f"\nFILE: {file_path.name}")

    df = pd.read_excel(file_path, header=2)

    # Remove completely empty rows and columns
    df = df.dropna(how="all").dropna(axis=1, how="all")

    print("\nShape after removing completely empty rows/columns:", df.shape)

    print("\nActual column names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nFirst 5 records:")
    print(df.head().to_string(index=False))

    print("\nLast 3 records:")
    print(df.tail(3).to_string(index=False))


print("\n\nDETAILED INSPECTION COMPLETED!")
