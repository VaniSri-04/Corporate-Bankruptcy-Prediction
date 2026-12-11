
from pathlib import Path
import pandas as pd

PROJECT_PATH = Path(__file__).resolve().parent.parent

RAW_FOLDER = PROJECT_PATH / "data" / "ibbi" / "raw"
OUTPUT_FOLDER = PROJECT_PATH / "data" / "ibbi" / "processed"

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

FILES = {
    "IBBI-1.xlsx": {
        "cin": "CIN Number",
        "name": "Name of Corporate Debtor",
        "output": "ibbi_liquidation.csv",
        "numeric": [
            "Total Admitted Claims During CIRP",
            "Admitted claims of FCs During CIRP",
            "Admitted Claims of OCs during CIRP",
            "No. of Resolution Plans received",
            "Highest Resolution Value Proposed"
        ]
    },
    "IBBI-2.xlsx": {
        "cin": "CIN",
        "name": "Name of Corporate Debtor",
        "output": "ibbi_resolution.csv",
        "numeric": [
            "Total Admitted Claims",
            "Admitted Claims of FCs",
            "Admitted Claims of OCs",
            "Liquidation Value",
            "Realisable Amount by FCs",
            "Realisable Amount by OCs"
        ]
    }
}

for filename, config in FILES.items():

    print(f"\n{'=' * 50}")
    print("Cleaning:", filename)

    file_path = RAW_FOLDER / filename

    # Actual column headers start at Excel row 4
    df = pd.read_excel(file_path, header=3)

    # Standardize column names
    df.columns = df.columns.astype(str).str.strip()

    # Remove completely empty rows and columns
    df = df.dropna(how="all").dropna(axis=1, how="all")

    original_rows = len(df)

    # Remove rows without CIN (footer/disclaimer rows)
    cin_column = config["cin"]
    df[cin_column] = df[cin_column].astype("string").str.strip()

    invalid_cin = (
        df[cin_column].isna()
        | df[cin_column].eq("")
    )

    removed_rows = int(invalid_cin.sum())
    df = df.loc[~invalid_cin].copy()

    # Clean text columns
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].replace("", pd.NA)

    # Convert financial and count columns to numeric
    for col in config["numeric"]:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col].replace(["NA", "N/A", "-", ""], pd.NA),
                errors="coerce"
            )

    # Convert date columns
    date_columns = [
        col for col in df.columns
        if "Date" in col
    ]

    for col in date_columns:
        df[col] = pd.to_datetime(
            df[col], errors="coerce", dayfirst=True
        )

    # Save cleaned CSV
    output_path = OUTPUT_FOLDER / config["output"]
    df.to_csv(output_path, index=False, date_format="%Y-%m-%d")

    print("Rows before cleaning:", original_rows)
    print("Rows removed (missing CIN):", removed_rows)
    print("Rows after cleaning:", len(df))
    print("Columns:", len(df.columns))
    print("Missing values:", df.isnull().sum().sum())
    print("Duplicate rows:", df.duplicated().sum())
    print("Saved:", output_path.name)

print("\nIBBI DATA CLEANING COMPLETED!")
