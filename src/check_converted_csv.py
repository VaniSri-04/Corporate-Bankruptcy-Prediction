from pathlib import Path
import pandas as pd

PROJECT_PATH = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_PATH / "data" / "polish" / "processed"

for file_path in sorted(DATA_FOLDER.glob("*.csv")):
    df = pd.read_csv(file_path)

    print(f"\n{'=' * 45}")
    print("File:", file_path.name)
    print("Shape:", df.shape)
    print("Duplicate rows:", df.duplicated().sum())
    print("Target column:", df.columns[-1])
    print("Target data type:", df["class"].dtype)
    print("Missing values:", df.isnull().sum().sum())
    print("Infinite values:", df.select_dtypes(include="number").isin([float("inf"), float("-inf")]).sum().sum())
    print("Target values:", df["class"].value_counts().to_dict())

print("\nCSV VERIFICATION COMPLETED!")