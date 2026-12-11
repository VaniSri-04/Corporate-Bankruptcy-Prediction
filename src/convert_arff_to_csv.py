
from pathlib import Path
import arff
import pandas as pd

PROJECT_PATH = Path(__file__).resolve().parent.parent

RAW_FOLDER = PROJECT_PATH / "data" / "polish" / "raw"
OUTPUT_FOLDER = PROJECT_PATH / "data" / "polish" / "processed"

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

for file_path in sorted(RAW_FOLDER.glob("*.arff")):

    print(f"\nConverting: {file_path.name}")

    with open(file_path, "r", encoding="utf-8") as file:
        dataset = arff.load(file)

    columns = [attribute[0] for attribute in dataset["attributes"]]
    df = pd.DataFrame(dataset["data"], columns=columns)

    # Convert financial attributes into numeric values
    for column in columns[:-1]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Convert target into numeric values
    df["class"] = pd.to_numeric(df["class"], errors="raise").astype("int64")

    # Save CSV without changing the original ARFF file
    output_path = OUTPUT_FOLDER / f"{file_path.stem}.csv"
    df.to_csv(output_path, index=False)

    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Missing values:", df.isnull().sum().sum())
    print("Target distribution:")
    print(df["class"].value_counts().to_dict())
    print("Saved:", output_path.name)

print("\nALL ARFF FILES CONVERTED SUCCESSFULLY!")
