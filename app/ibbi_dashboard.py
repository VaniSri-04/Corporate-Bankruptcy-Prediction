
import streamlit as st
import pandas as pd
import plotly.express as px
import re

from sqlalchemy import text
from database import get_database_engine

from styles import PALETTE, style_fig
from ui import page_header, section, kpi_strip, note_list, status, footnote, chart


# Required columns for Liquidation dataset
LIQUIDATION_COLUMNS = [
    "Sl. No.",
    "CIN Number",
    "Name of Corporate Debtor",
    "Trigerred by",
    "NCLT Bench",
    "Defunct (Yes / No)",
    "Date of Commencement of Insolvency",
    "Date of Order of Liquidation",
    "Total Admitted Claims During CIRP",
    "Admitted claims of FCs During CIRP",
    "Admitted Claims of OCs during CIRP",
    "No. of Resolution Plans received",
    "Highest Resolution Value Proposed"
]


# Required columns for Resolution dataset
RESOLUTION_COLUMNS = [
    "Sl. No.",
    "CIN",
    "Name of Corporate Debtor",
    "Triggered by",
    "NCLT Bench",
    "Defunct (Yes / No)",
    "Date of Commencement of Insolvency",
    "Date of NCLT Order approving Resolution",
    "Total Admitted Claims",
    "Admitted Claims of FCs",
    "Admitted Claims of OCs",
    "Liquidation Value",
    "Realisable Amount by FCs",
    "Realisable Amount by OCs"
]


# MySQL column-name alternatives
COLUMN_ALIASES = {
    "triggeredby": ["trigerredby", "triggeredby"],
    "trigerredby": ["trigerredby", "triggeredby"],
    "realisableamountbyfcs": [
        "realisableamountbyfcs",
        "realisableamountfc",
        "realisableamountfcs"
    ],
    "realisableamountbyocs": [
        "realisableamountbyocs",
        "realisableamountoc",
        "realisableamountocs"
    ]
}


def normalize_column(column):
    """Normalize column names for flexible header matching."""

    return re.sub(r"[^a-z0-9]", "", str(column).lower())



def read_uploaded_file(uploaded_file):
    """Read CSV or Excel files with automatic header-row detection."""

    uploaded_file.seek(0)

    # Read the file without assuming the header position
    if uploaded_file.name.lower().endswith(".csv"):
        raw_df = pd.read_csv(
            uploaded_file,
            header=None
        )
    else:
        raw_df = pd.read_excel(
            uploaded_file,
            header=None
        )

    # Find the row containing the actual column headers
    header_row = None

    for index, row in raw_df.iterrows():

        values = [
            normalize_column(value)
            for value in row
        ]

        if "slno" in values:
            header_row = index
            break

    if header_row is None:
        raise ValueError(
            "Could not identify the column header row. "
            "Please upload a valid IBBI dataset."
        )

    # Extract column names
    columns = raw_df.iloc[header_row].tolist()

    # Remove completely empty column names
    columns = [
        str(column).strip()
        if pd.notna(column)
        else f"Unnamed_{index}"
        for index, column in enumerate(columns)
    ]

    # Actual records begin after the header row
    data_start = header_row + 1

    # Check whether the next row contains column numbering
    if data_start < len(raw_df):

        numbering_row = raw_df.iloc[data_start].tolist()

        expected_numbers = list(
            range(1, len(columns) + 1)
        )

        actual_numbers = pd.to_numeric(
            pd.Series(numbering_row[:len(columns)]),
            errors="coerce"
        ).tolist()

        if actual_numbers == expected_numbers:
            data_start += 1

    # Extract actual company records
    df = raw_df.iloc[data_start:].copy()

    df.columns = columns

    # Remove completely empty rows and columns
    df = df.dropna(how="all")
    df = df.dropna(axis=1, how="all")

    return df.reset_index(drop=True)



def get_column(df, required_name):
    """Find a column using normalized names and known alternatives."""

    target = normalize_column(required_name)

    alternatives = COLUMN_ALIASES.get(target, [target])

    for column in df.columns:

        actual = normalize_column(column)

        if actual in alternatives:
            return column

    raise ValueError(f"Column not found: {required_name}")


def validate_columns(df, required_columns):
    """Check whether all required columns are present."""

    missing_columns = []

    for required in required_columns:

        try:
            get_column(df, required)

        except ValueError:
            missing_columns.append(required)

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )




def prepare_numeric_column(df, column_name):
    """Convert a financial column into numeric values."""

    actual_column = get_column(df, column_name)

    original = df[actual_column]

    cleaned = (
        original.astype("string")
        .str.replace(",", "", regex=False)
        .str.replace("₹", "", regex=False)
        .str.strip()
    )

    # Extract the numeric amount from the beginning of the value
    extracted = cleaned.str.extract(
        r"^\s*(-?\d+(?:\.\d+)?)",
        expand=False
    )

    converted = pd.to_numeric(extracted, errors="coerce")

    invalid = original.notna() & converted.isna()

    if invalid.any():
        invalid_values = original[invalid].unique().tolist()

        raise ValueError(
            f"Invalid numeric values found in '{actual_column}': "
            f"{invalid_values[:20]}"
        )

    df[actual_column] = converted

    return df



def format_amount(value):
    """Format financial values safely."""

    if pd.isna(value):
        return "N/A"

    return f"₹{value:,.2f} Cr"


def create_bench_data(df):
    """Create NCLT Bench-wise case counts."""

    bench_column = get_column(df, "NCLT Bench")

    bench_data = (
        df[bench_column]
        .dropna()
        .astype(str)
        .str.strip()
    )

    bench_data = bench_data[bench_data != ""]

    bench_data = (
        bench_data
        .value_counts()
        .rename_axis("nclt_bench")
        .reset_index(name="total_cases")
    )

    return bench_data


# --------------------------------------------------
# SHARED CHART HELPERS (presentation only)
# --------------------------------------------------

def show_bench_chart(bench_data, title, colour):
    """Horizontal bench-wise case count chart, largest bench at the top."""

    chart_data = bench_data.sort_values("total_cases", ascending=True)

    fig = px.bar(
        chart_data,
        x="total_cases",
        y="nclt_bench",
        orientation="h",
        labels={
            "nclt_bench": "",
            "total_cases": "Number of cases"
        },
        text="total_cases",
        title=title
    )

    fig.update_traces(
        marker_color=colour,
        texttemplate="%{x:,}",
        hovertemplate="%{y}<br>%{x:,} cases<extra></extra>",
    )

    style_fig(
        fig,
        height=max(320, 26 * len(chart_data) + 90),
        horizontal=True
    )

    chart(fig)


# --------------------------------------------------
# LIQUIDATION INSIGHTS
# --------------------------------------------------

def show_liquidation_insights(df, bench_data):

    section("Key insights")

    insights = []

    total_cases = len(df)

    # Insight 1: Highest cases by NCLT Bench
    if not bench_data.empty and total_cases > 0:

        highest = bench_data.iloc[0]

        percentage = (
            highest["total_cases"] / total_cases
        ) * 100

        insights.append(
            f"**Highest case concentration:** "
            f"{highest['nclt_bench']} has the highest number "
            f"of liquidation cases ({highest['total_cases']:,}), "
            f"representing {percentage:.1f}% of all records."
        )

    # Insight 2: Triggering authority
    try:

        trigger_column = get_column(df, "Trigerred by")

        trigger_data = (
            df[trigger_column]
            .dropna()
            .astype(str)
            .str.strip()
        )

        trigger_data = trigger_data[trigger_data != ""]

        trigger_counts = trigger_data.value_counts()

        if not trigger_counts.empty:

            highest_trigger = trigger_counts.index[0]

            insights.append(
                f"**Initiating authority:** "
                f"{highest_trigger} accounts for the highest "
                f"number of recorded liquidation cases "
                f"({trigger_counts.iloc[0]:,})."
            )

    except ValueError:
        pass

    # Insight 3: Defunct company distribution
    try:

        defunct_column = get_column(
            df,
            "Defunct (Yes / No)"
        )

        defunct_data = (
            df[defunct_column]
            .astype(str)
            .str.strip()
            .str.lower()
            .value_counts()
        )

        if not defunct_data.empty:

            yes_count = defunct_data.get("yes", 0)

            no_count = defunct_data.get("no", 0)

            insights.append(
                f"**Defunct company status:** "
                f"{yes_count:,} records are marked Yes "
                f"and {no_count:,} records are marked No."
            )

    except ValueError:
        pass

    if insights:

        note_list(insights)

    else:
        st.info(
            "Not enough information to generate insights."
        )


# --------------------------------------------------
# RESOLUTION INSIGHTS
# --------------------------------------------------

def show_resolution_insights(
    df,
    bench_data,
    admitted,
    fc_amount,
    oc_amount
):

    section("Key insights")

    insights = []

    total_cases = len(df)

    # Insight 1: Highest cases by NCLT Bench
    if not bench_data.empty and total_cases > 0:

        highest = bench_data.iloc[0]

        percentage = (
            highest["total_cases"] / total_cases
        ) * 100

        insights.append(
            f"**Highest case concentration:** "
            f"{highest['nclt_bench']} has the highest number "
            f"of resolution cases ({highest['total_cases']:,}), "
            f"representing {percentage:.1f}% of all records."
        )

    # Insight 2: FC realisable amount comparison
    if (
        pd.notna(admitted)
        and admitted > 0
        and pd.notna(fc_amount)
    ):

        fc_percentage = (fc_amount / admitted) * 100

        insights.append(
            f"**FC realisable amount:** "
            f"{format_amount(fc_amount)} represents "
            f"{fc_percentage:.2f}% of total admitted claims."
        )

    # Insight 3: OC realisable amount comparison
    if (
        pd.notna(admitted)
        and admitted > 0
        and pd.notna(oc_amount)
    ):

        oc_percentage = (oc_amount / admitted) * 100

        insights.append(
            f"**OC realisable amount:** "
            f"{format_amount(oc_amount)} represents "
            f"{oc_percentage:.2f}% of total admitted claims."
        )

    if insights:

        note_list(insights)

    else:
        st.info(
            "Not enough financial information to generate insights."
        )


# --------------------------------------------------
# RECOVERY PERCENTAGES (display helper)
# --------------------------------------------------

def recovery_percentages(admitted, fc_amount, oc_amount):
    """
    Recovery shares of total admitted claims, in percent.

    FC recovery      = FC realisable / admitted claims
    OC recovery      = OC realisable / admitted claims
    Overall recovery = (FC + OC realisable) / admitted claims
    Haircut          = 100 - overall recovery

    Returns None for any value that cannot be calculated.
    """

    if pd.isna(admitted) or admitted <= 0:
        return None, None, None, None

    fc_pct = (fc_amount / admitted) * 100 if pd.notna(fc_amount) else None
    oc_pct = (oc_amount / admitted) * 100 if pd.notna(oc_amount) else None

    if fc_pct is None and oc_pct is None:
        return fc_pct, oc_pct, None, None

    overall_pct = (fc_pct or 0) + (oc_pct or 0)
    haircut_pct = 100 - overall_pct

    return fc_pct, oc_pct, overall_pct, haircut_pct


def format_pct(value):

    if value is None or pd.isna(value):
        return "N/A"

    return f"{value:.2f}%"


# --------------------------------------------------
# LIQUIDATION ANALYTICS
# --------------------------------------------------

def show_liquidation_analytics(df):

    bench_data = create_bench_data(df)

    kpi_strip([
        {
            "label": "Liquidation cases",
            "value": f"{len(df):,}",
            "note": "Records in the selected dataset",
        },
        {
            "label": "NCLT benches",
            "value": f"{len(bench_data):,}",
            "note": "Benches with at least one case",
        },
    ])

    section(
        "Liquidation cases by NCLT bench",
        "Where liquidation cases in this dataset were heard.",
    )

    if not bench_data.empty:

        show_bench_chart(
            bench_data,
            "Bench-wise liquidation distribution",
            PALETTE["navy"]
        )

    else:

        st.info(
            "No NCLT Bench information available."
        )

    # Automatic insights
    show_liquidation_insights(
        df,
        bench_data
    )

    footnote(
        "Source: IBBI Liquidation dataset. "
        "Case counts represent the records in the selected dataset."
    )


# --------------------------------------------------
# RESOLUTION ANALYTICS
# --------------------------------------------------

def show_resolution_analytics(df):

    bench_data = create_bench_data(df)

    kpi_strip([
        {
            "label": "Resolution cases",
            "value": f"{len(df):,}",
            "note": "Records in the selected dataset",
        },
        {
            "label": "NCLT benches",
            "value": f"{len(bench_data):,}",
            "note": "Benches with at least one case",
        },
    ])

    section(
        "Resolution cases by NCLT bench",
        "Where cases that yielded resolution plans were heard.",
    )

    if not bench_data.empty:

        show_bench_chart(
            bench_data,
            "Bench-wise resolution distribution",
            PALETTE["slate"]
        )

    else:

        st.info(
            "No NCLT Bench information available."
        )

    # Financial analysis
    admitted_column = get_column(
        df,
        "Total Admitted Claims"
    )

    fc_column = get_column(
        df,
        "Realisable Amount by FCs"
    )

    oc_column = get_column(
        df,
        "Realisable Amount by OCs"
    )

    # Ensure financial values are numeric
    for column in [
        admitted_column,
        fc_column,
        oc_column
    ]:

        df = prepare_numeric_column(
            df,
            column
        )

    admitted = df[admitted_column].sum(
        min_count=1
    )

    fc_amount = df[fc_column].sum(
        min_count=1
    )

    oc_amount = df[oc_column].sum(
        min_count=1
    )

    section(
        "Resolution financial analysis",
        "Aggregate admitted claims and amounts realisable by financial "
        "creditors (FCs) and operational creditors (OCs).",
    )

    kpi_strip([
        {
            "label": "Admitted claims",
            "value": format_amount(admitted),
        },
        {
            "label": "FC realisable amount",
            "value": format_amount(fc_amount),
        },
        {
            "label": "OC realisable amount",
            "value": format_amount(oc_amount),
        },
    ])

    fc_pct, oc_pct, overall_pct, haircut_pct = recovery_percentages(
        admitted,
        fc_amount,
        oc_amount
    )

    kpi_strip([
        {
            "label": "FC recovery",
            "value": format_pct(fc_pct),
            "note": "FC realisable as % of admitted claims",
        },
        {
            "label": "OC recovery",
            "value": format_pct(oc_pct),
            "note": "OC realisable as % of admitted claims",
        },
        {
            "label": "Overall recovery",
            "value": format_pct(overall_pct),
            "note": "(FC + OC realisable) / admitted claims",
            "tone": "good",
        },
        {
            "label": "Haircut",
            "value": format_pct(haircut_pct),
            "note": "100% minus overall recovery",
            "tone": "risk",
        },
    ])

    # Financial comparison chart
    financial_chart = pd.DataFrame({
        "Category": [
            "Total Admitted Claims",
            "FC Realisable Amount",
            "OC Realisable Amount"
        ],
        "Amount (₹ Crore)": [
            admitted,
            fc_amount,
            oc_amount
        ]
    })

    financial_chart = financial_chart.dropna(
        subset=["Amount (₹ Crore)"]
    )

    if not financial_chart.empty:

        fig = px.bar(
            financial_chart,
            x="Category",
            y="Amount (₹ Crore)",
            color="Category",
            color_discrete_map={
                "Total Admitted Claims": PALETTE["navy"],
                "FC Realisable Amount": PALETTE["gold"],
                "OC Realisable Amount": PALETTE["sage"],
            },
            text="Amount (₹ Crore)",
            title="Admitted Claims vs Realisable Amount",
            labels={"Category": ""}
        )

        fig.update_traces(
            texttemplate="₹%{y:,.2f} Cr",
            hovertemplate="%{x}<br>₹%{y:,.2f} Cr<extra></extra>",
        )

        fig.update_layout(
            showlegend=False,
            bargap=0.45,
            yaxis_title="Amount (₹ Crore)"
        )

        fig.update_yaxes(tickprefix="₹", tickformat=",.0f")

        style_fig(fig, height=400)

        chart(fig)

    # Automatic insights
    show_resolution_insights(
        df,
        bench_data,
        admitted,
        fc_amount,
        oc_amount
    )

    footnote(
        "Note: Amounts are aggregate figures from the selected "
        "IBBI Resolution dataset. The ₹ Crore unit must be verified "
        "against the original source file. These figures do not "
        "represent guaranteed recovery for individual creditors."
    )


# --------------------------------------------------
# LIQUIDATION TAB - DATA SOURCE
# --------------------------------------------------

def show_liquidation_tab():

    source = st.radio(
        "Liquidation Data Source",
        ["MySQL Database", "Upload File"],
        horizontal=True,
        key="liquidation_source"
    )

    try:

        if source == "MySQL Database":

            engine = get_database_engine()

            with engine.connect() as connection:

                df = pd.read_sql(
                    text("SELECT * FROM ibbi_liquidation"),
                    connection
                )

            status(
                "Liquidation data loaded from MySQL."
            )

        else:

            uploaded_file = st.file_uploader(
                "Upload Liquidation CSV or Excel file",
                type=["csv", "xlsx"],
                key="liquidation_upload"
            )

            if uploaded_file is None:

                st.info(
                    "Upload a Liquidation CSV or Excel file to continue."
                )

                return

            df = read_uploaded_file(
                uploaded_file
            )

            if df.empty:
                raise ValueError(
                    "The uploaded file contains no data."
                )

            validate_columns(
                df,
                LIQUIDATION_COLUMNS
            )

            status(
                "Liquidation file validated successfully."
            )

        show_liquidation_analytics(df)

    except Exception as error:

        st.error(
            f"Liquidation error: {error}"
        )


# --------------------------------------------------
# RESOLUTION TAB - DATA SOURCE
# --------------------------------------------------

def show_resolution_tab():

    source = st.radio(
        "Resolution Data Source",
        ["MySQL Database", "Upload File"],
        horizontal=True,
        key="resolution_source"
    )

    try:

        if source == "MySQL Database":

            engine = get_database_engine()

            with engine.connect() as connection:

                df = pd.read_sql(
                    text("SELECT * FROM ibbi_resolution"),
                    connection
                )

            status(
                "Resolution data loaded from MySQL."
            )

        else:

            uploaded_file = st.file_uploader(
                "Upload Resolution CSV or Excel file",
                type=["csv", "xlsx"],
                key="resolution_upload"
            )

            if uploaded_file is None:

                st.info(
                    "Upload a Resolution CSV or Excel file to continue."
                )

                return

            df = read_uploaded_file(
                uploaded_file
            )

            if df.empty:
                raise ValueError(
                    "The uploaded file contains no data."
                )

            validate_columns(
                df,
                RESOLUTION_COLUMNS
            )

            status(
                "Resolution file validated successfully."
            )

        show_resolution_analytics(df)

    except Exception as error:

        st.error(
            f"Resolution error: {error}"
        )


# --------------------------------------------------
# MAIN IBBI DASHBOARD
# --------------------------------------------------

def show_ibbi_dashboard():

    page_header(
        "Indian insolvency analytics",
        "Liquidation and resolution cases from IBBI records. Load each "
        "dataset from MySQL or upload an IBBI CSV or Excel file.",
    )

    liquidation_tab, resolution_tab = st.tabs([
        "Liquidation Analytics",
        "Resolution Analytics"
    ])

    with liquidation_tab:
        show_liquidation_tab()

    with resolution_tab:
        show_resolution_tab()
