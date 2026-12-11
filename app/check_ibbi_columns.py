import pandas as pd

files = [
    "data/ibbi/processed/ibbi_liquidation.csv",
    "data/ibbi/processed/ibbi_resolution.csv"
]

for file in files:
    df = pd.read_csv(file, nrows=1)

    print("\nFILE:", file)
    print(df.columns.tolist())