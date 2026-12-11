
from pathlib import Path
import pandas as pd

PROJECT_PATH = Path(__file__).resolve().parent.parent

INPUT_FOLDER = PROJECT_PATH / "data" / "polish" / "processed"
OUTPUT_FOLDER = PROJECT_PATH / "data" / "polish" / "processed"

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

for file_path in sorted(INPUT_FOLDER.glob("*.csv")):

    print(f"\nCleaning: {file_path.name}")

    df = pd.read_csv(file_path)

    original_rows = len(df)

    # Remove exact duplicate records
    df = df.drop_duplicates().copy()

    # Convert financial attributes to numeric
    feature_columns = [col for col in df.columns if col != "class"]

    for col in feature_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Replace infinite values with missing values
    df[feature_columns] = df[feature_columns].replace(
        [float("inf"), float("-inf")], float("nan")
    )

    # Check target validity
    df["class"] = pd.to_numeric(df["class"], errors="coerce")

    invalid_targets = df["class"].isna().sum()

    if invalid_targets > 0:
        raise ValueError(
            f"Invalid target values found in {file_path.name}"
        )

    df["class"] = df["class"].astype("int64")

    if not df["class"].isin([0, 1]).all():
        raise ValueError(
            f"Unexpected target labels in {file_path.name}"
        )

    # Save cleaned dataset
    df.to_csv(file_path, index=False)

    print("Original rows:", original_rows)
    print("Rows after duplicate removal:", len(df))
    print("Duplicates removed:", original_rows - len(df))
    print("Missing values:", df.isnull().sum().sum())
    print("Target distribution:", df["class"].value_counts().to_dict())
    print("Saved:", file_path.name)

print("\nALL POLISH DATASETS CLEANED!")
