
from pathlib import Path
import pandas as pd

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

PROJECT_PATH = Path(__file__).resolve().parent.parent

POLISH_FOLDER = PROJECT_PATH / "data" / "polish" / "processed"
IBBI_FOLDER = PROJECT_PATH / "data" / "ibbi" / "processed"

# MySQL credentials
username = "root"
from pathlib import Path
import tomllib

secrets_path = (
    Path(__file__).resolve().parents[1]
    / ".streamlit"
    / "secrets.toml"
)

with open(secrets_path, "rb") as file:
    secrets = tomllib.load(file)

password = secrets["mysql"]["password"]

connection_url = URL.create(
    drivername="mysql+pymysql",
    username=username,
    password=password,
    host="localhost",
    port=3306,
    database="corporate_distress_db"
)

engine = create_engine(connection_url)

# Polish financial attribute columns
attributes = [f"Attr{i}" for i in range(1, 65)]

# IBBI source-to-database column mapping
liquidation_mapping = {
    "Sl. No.": "serial_number",
    "CIN Number": "cin",
    "Name of Corporate Debtor": "corporate_debtor",
    "Trigerred by": "triggered_by",
    "NCLT Bench": "nclt_bench",
    "Defunct (Yes / No)": "defunct_status",
    "Date of Commencement of Insolvency": "insolvency_start_date",
    "Date of Order of Liquidation": "liquidation_order_date",
    "Total Admitted Claims During CIRP": "total_admitted_claims",
    "Admitted claims of FCs During CIRP": "admitted_claims_fc",
    "Admitted Claims of OCs during CIRP": "admitted_claims_oc",
    "No. of Resolution Plans received": "resolution_plans_received",
    "Highest Resolution Value Proposed": "highest_resolution_value"
}

resolution_mapping = {
    "Sl. No.": "serial_number",
    "CIN": "cin",
    "Name of Corporate Debtor": "corporate_debtor",
    "Triggered by": "triggered_by",
    "NCLT Bench": "nclt_bench",
    "Defunct (Yes / No)": "defunct_status",
    "Date of Commencement of Insolvency": "insolvency_start_date",
    "Date of NCLT Order approving Resolution": "resolution_approval_date",
    "Total Admitted Claims": "total_admitted_claims",
    "Admitted Claims of FCs": "admitted_claims_fc",
    "Admitted Claims of OCs": "admitted_claims_oc",
    "Liquidation Value": "liquidation_value",
    "Realisable Amount by FCs": "realisable_amount_fc",
    "Realisable Amount by OCs": "realisable_amount_oc"
}

def load_ibbi_file(filename, mapping, table_name, date_columns, numeric_columns):

    df = pd.read_csv(IBBI_FOLDER / filename)

    df.columns = df.columns.astype(str).str.strip()

    missing_columns = set(mapping.keys()) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns in {filename}: {missing_columns}"
        )

    df = df.rename(columns=mapping)

    output_columns = list(mapping.values())
    df = df[output_columns].copy()

    # Convert numeric columns
    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Convert dates
    for col in date_columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    return df


try:
    print("Preparing datasets...")

    # Prepare all five Polish files
    polish_data = []

    for file_path in sorted(POLISH_FOLDER.glob("*.csv")):

        df = pd.read_csv(file_path)

        missing_columns = set(attributes + ["class"]) - set(df.columns)

        if missing_columns:
            raise ValueError(
                f"Missing columns in {file_path.name}: {missing_columns}"
            )

        df = df[attributes + ["class"]].copy()

        year = int(file_path.stem.replace("year", ""))

        df.insert(0, "dataset_year", year)

        polish_data.append(df)

        print(f"Prepared {file_path.name}: {len(df)} records")

    polish_df = pd.concat(polish_data, ignore_index=True)

    # Prepare IBBI datasets
    liquidation_df = load_ibbi_file(
        "ibbi_liquidation.csv",
        liquidation_mapping,
        "ibbi_liquidation",
        ["insolvency_start_date", "liquidation_order_date"],
        [
            "serial_number",
            "total_admitted_claims",
            "admitted_claims_fc",
            "admitted_claims_oc",
            "resolution_plans_received",
            "highest_resolution_value"
        ]
    )

    resolution_df = load_ibbi_file(
        "ibbi_resolution.csv",
        resolution_mapping,
        "ibbi_resolution",
        ["insolvency_start_date", "resolution_approval_date"],
        [
            "serial_number",
            "total_admitted_claims",
            "admitted_claims_fc",
            "admitted_claims_oc",
            "liquidation_value",
            "realisable_amount_fc",
            "realisable_amount_oc"
        ]
    )

    print("\nPrepared IBBI liquidation:", len(liquidation_df))
    print("Prepared IBBI resolution:", len(resolution_df))

    # Load all datasets in one transaction
    # Existing table records are cleared to prevent duplicate loading.
    with engine.begin() as connection:

        connection.execute(text("DELETE FROM polish_financials"))
        connection.execute(text("DELETE FROM ibbi_liquidation"))
        connection.execute(text("DELETE FROM ibbi_resolution"))

        polish_df.to_sql(
            "polish_financials",
            con=connection,
            if_exists="append",
            index=False,
            chunksize=500
        )

        liquidation_df.to_sql(
            "ibbi_liquidation",
            con=connection,
            if_exists="append",
            index=False,
            chunksize=500
        )

        resolution_df.to_sql(
            "ibbi_resolution",
            con=connection,
            if_exists="append",
            index=False,
            chunksize=500
        )

    print("\nDATA LOADING COMPLETED!")

    # Verify database record counts
    with engine.connect() as connection:

        for table in [
            "polish_financials",
            "ibbi_liquidation",
            "ibbi_resolution"
        ]:

            count = connection.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            ).scalar()

            print(f"{table}: {count} records")

except Exception as error:
    print("\nDATA LOADING FAILED!")
    raise error

finally:
    engine.dispose()
