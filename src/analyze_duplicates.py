from pathlib import Path
import pandas as pd

PROJECT_PATH = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_PATH / "data" / "polish" / "processed"

for file_path in sorted(DATA_FOLDER.glob("*.csv")):
    df = pd.read_csv(file_path)

    feature_columns = [col for col in df.columns if col != "class"]

    # Exact duplicate rows (including target)
    exact_duplicates = df.duplicated().sum()

    # Duplicate financial attributes, irrespective of target
    feature_duplicates = df.duplicated(
        subset=feature_columns,
        keep="first"
    ).sum()

    # Check whether identical financial attributes have different targets
    target_counts = (
        df.groupby(feature_columns, dropna=False)["class"]
        .nunique()
    )

    conflicting_groups = (target_counts > 1).sum()

    print(f"\n{'=' * 50}")
    print("Dataset:", file_path.name)
    print("Total records:", len(df))
    print("Exact duplicate rows:", exact_duplicates)
    print("Duplicate feature rows:", feature_duplicates)
    print("Conflicting target groups:", conflicting_groups)

print("\nDUPLICATE ANALYSIS COMPLETED!")