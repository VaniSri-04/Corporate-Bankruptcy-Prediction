
import html
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import shap

from styles import PALETTE, style_fig
from ui import page_header, section, kpi_strip, status, footnote, chart


ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = ROOT / "models" / "xgboost_final.pkl"
THRESHOLD_PATH = ROOT / "models" / "xgboost_threshold.pkl"
DATA_DIR = ROOT / "data" / "polish" / "processed"
SAMPLE_PATH = ROOT / "data" / "polish" / "samples" / "sample_test_data.csv"


FEATURE_NAMES = {
    "Attr27": "Profit on Operating Activities / Financial Expenses",
    "Attr46": "Quick Ratio: (Current Assets - Inventory) / Short-term Liabilities",
    "Attr5": "Cash-based Liquidity Ratio",
    "Attr26": "(Net Profit + Depreciation) / Total Liabilities",
    "Attr39": "Profit on Sales / Sales",
    "Attr24": "3-Year Gross Profit / Total Assets",
    "Attr21": "Current-year Sales / Previous-year Sales",
    "Attr58": "Total Costs / Total Sales",
    "Attr13": "(Gross Profit + Depreciation) / Sales",
    "Attr34": "Operating Expenses / Total Liabilities"
}


@st.cache_resource
def load_model_artifacts():

    model = joblib.load(MODEL_PATH)
    threshold = joblib.load(THRESHOLD_PATH)
    imputer = joblib.load(DATA_DIR / "imputer.pkl")
    scaler = joblib.load(DATA_DIR / "scaler.pkl")
    features = joblib.load(DATA_DIR / "feature_columns.pkl")

    return model, threshold, imputer, scaler, features


def generate_predictions(data, already_scaled=False):

    model, threshold, imputer, scaler, features = load_model_artifacts()

    sample_ids = (
        data["sample_id"].astype(str).reset_index(drop=True)
        if "sample_id" in data.columns
        else pd.Series(
            [f"RECORD_{i + 1:03d}" for i in range(len(data))]
        )
    )

    X = data.drop(
        columns=["sample_id", "class"],
        errors="ignore"
    )

    missing_columns = set(features) - set(X.columns)
    extra_columns = set(X.columns) - set(features)

    if missing_columns or extra_columns:
        raise ValueError(
            f"Missing features: {sorted(missing_columns)}\n"
            f"Unexpected columns: {sorted(extra_columns)}"
        )
    X = X[features].copy()

    for column in features:
        original_values = X[column]
        converted_values = pd.to_numeric(original_values, errors="coerce")

        invalid_mask = original_values.notna() & converted_values.isna()

        if invalid_mask.any():
            raise ValueError(
                f"Invalid non-numeric values found in column '{column}'. "
                "Please upload a CSV containing numeric values only."
            )

        X[column] = converted_values

    X = X.replace([np.inf, -np.inf], np.nan)

    if X.isna().all().any():
        invalid_columns = X.columns[X.isna().all()].tolist()
        raise ValueError(
            f"These columns contain no usable numeric values: "
            f"{invalid_columns}"
        )

    if already_scaled:
        transformed_data = X.to_numpy(dtype=float)
    else:
        imputed_data = imputer.transform(X)
        transformed_data = scaler.transform(imputed_data)

    probabilities = model.predict_proba(transformed_data)[:, 1]
    predictions = (probabilities >= threshold).astype(int)

    results = pd.DataFrame({
        "Record ID": sample_ids,
        "Bankruptcy Risk Score (%)": np.round(
            probabilities * 100, 2
        ),
        "Predicted Class": predictions,
        "Risk Status": [
            "Potential Bankruptcy Risk" if value == 1
            else "Lower Predicted Risk"
            for value in predictions
        ]
    })

    return results, threshold, transformed_data


def display_results(results, threshold):

    section(
        "Prediction results",
        "Each record's bankruptcy risk score compared with the model's "
        "decision threshold.",
    )

    total_records = len(results)
    flagged_records = (
        results["Predicted Class"] == 1
    ).sum()

    kpi_strip([
        {
            "label": "Total records",
            "value": f"{total_records:,}",
        },
        {
            "label": "Potential risk alerts",
            "value": f"{int(flagged_records):,}",
            "note": "Score at or above the threshold",
            "tone": "risk" if flagged_records else None,
        },
        {
            "label": "Lower predicted risk",
            "value": f"{int(total_records - flagged_records):,}",
            "note": "Score below the threshold",
            "tone": "good",
        },
        {
            "label": "Decision threshold",
            "value": f"{threshold:.0%}",
            "tone": "gold",
        },
    ])

    # Score distribution with the threshold marked
    fig = px.histogram(
        results,
        x="Bankruptcy Risk Score (%)",
        color="Risk Status",
        nbins=20,
        range_x=[0, 100],
        color_discrete_map={
            "Potential Bankruptcy Risk": PALETTE["risk"],
            "Lower Predicted Risk": PALETTE["sage"],
        },
        title="Distribution of risk scores",
        labels={"count": "Records"},
    )
    fig.update_traces(
        xbins=dict(start=0, end=100, size=5),
        hovertemplate="%{x}% score band<br>%{y} records<extra></extra>",
    )
    fig.add_vline(
        x=threshold * 100,
        line_width=1.5,
        line_dash="dash",
        line_color=PALETTE["gold"],
        annotation_text=f"Threshold {threshold:.0%}",
        annotation_position="top right",
        annotation_font=dict(size=12, color="#8E6A2C"),
    )
    fig.update_layout(
        barmode="stack",
        bargap=0.08,
        yaxis_title="Number of records",
        xaxis_title="Bankruptcy risk score (%)",
    )
    fig.update_xaxes(ticksuffix="%")
    style_fig(fig, height=330)
    fig.update_traces(selector=dict(type="histogram"), textposition=None)
    chart(fig)

    st.dataframe(
        results,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Bankruptcy Risk Score (%)": st.column_config.ProgressColumn(
                "Bankruptcy Risk Score (%)",
                min_value=0,
                max_value=100,
                format="%.2f%%",
            ),
            "Predicted Class": st.column_config.NumberColumn(
                "Predicted Class",
                help="1 = potential bankruptcy risk, 0 = lower predicted risk",
            ),
        },
    )

    csv_data = results.to_csv(index=False).encode("utf-8")

    download_col, _ = st.columns([1, 2])

    with download_col:
        st.download_button(
            label="Download prediction results (CSV)",
            data=csv_data,
            file_name="bankruptcy_prediction_results.csv",
            mime="text/csv",
            use_container_width=True
        )

    footnote(
        "These are model-generated early-warning scores, not "
        "confirmed bankruptcy outcomes. Flagged records require "
        "further financial review."
    )


def show_shap_importance():

    section(
        "Model explainability",
        "The financial indicators with the highest overall influence on "
        "bankruptcy predictions (mean absolute SHAP value).",
    )

    shap_path = ROOT / "reports" / "shap_feature_importance.csv"

    if not shap_path.exists():
        st.warning("SHAP feature importance file not found.")
        return

    shap_data = pd.read_csv(shap_path)

    top_features = shap_data.sort_values(
        "Mean_Absolute_SHAP",
        ascending=False
    ).head(10).copy()

    top_features["Financial Indicator"] = (
        top_features["Feature"].map(FEATURE_NAMES)
        .fillna(top_features["Feature"])
    )

    fig = px.bar(
        top_features.sort_values("Mean_Absolute_SHAP"),
        x="Mean_Absolute_SHAP",
        y="Financial Indicator",
        orientation="h",
        title="Top 10 financial indicators by SHAP importance",
        text="Mean_Absolute_SHAP",
        hover_data={"Feature": True},
        labels={
            "Mean_Absolute_SHAP": "Mean absolute SHAP value",
            "Financial Indicator": ""
        }
    )
    fig.update_traces(
        marker_color=PALETTE["navy"],
        texttemplate="%{x:.3f}",
        hovertemplate=(
            "%{y}<br>%{customdata[0]}<br>"
            "Mean |SHAP|: %{x:.4f}<extra></extra>"
        ),
    )
    style_fig(fig, height=440, horizontal=True)
    chart(fig)

    with st.expander("View SHAP importance table"):
        st.dataframe(
            top_features[
                ["Rank", "Feature", "Financial Indicator",
                 "Mean_Absolute_SHAP"]
            ],
            use_container_width=True,
            hide_index=True
        )

    footnote(
        "Higher SHAP importance indicates greater overall "
        "influence on model predictions. It does not indicate "
        "whether a ratio increases or decreases bankruptcy risk."
    )

    footnote(
        "Attr5 formula: [(Cash + Short-term Securities + "
        "Receivables - Short-term Liabilities) / "
        "(Operating Expenses - Depreciation)] × 365."
    )


@st.cache_resource
def load_shap_explainer():

    model, _, _, _, _ = load_model_artifacts()

    return shap.TreeExplainer(model)


def _risk_band(score, threshold, flagged):
    """Horizontal 0–100% band showing one score against the threshold."""

    score = float(min(max(score, 0), 100))
    thr = float(threshold) * 100
    colour = PALETTE["risk"] if flagged else "#4F6E56"

    return (
        '<div class="riskbar">'
        f'<div class="fill" style="width:{score:.2f}%"></div>'
        f'<div class="thr" style="left:{thr:.2f}%">'
        f"<span>Threshold {threshold:.0%}</span></div>"
        f'<div class="pin" style="left:{score:.2f}%;background:{colour}">'
        "</div></div>"
        '<div class="riskbar-scale"><span>0%</span><span>50%</span>'
        "<span>100%</span></div>"
    )


def show_individual_shap(results, transformed_data, features):

    section(
        "Individual record explanation",
        "Choose a record to see its risk score and the indicators that "
        "contributed most to its prediction.",
    )

    pick_col, score_col = st.columns([1, 1.6], gap="large")

    with pick_col:
        selected_record = st.selectbox(
            "Select a company / record",
            results["Record ID"].tolist(),
            key="individual_shap_record"
        )

    selected_index = results.index[
        results["Record ID"] == selected_record
    ][0]

    selected_result = results.loc[selected_index]

    flagged = int(selected_result["Predicted Class"]) == 1
    threshold = st.session_state.get(
        "prediction_threshold", load_model_artifacts()[1]
    )

    with score_col:
        verdict_class = "alert" if flagged else "ok"
        st.markdown(
            '<div class="panel">'
            '<div style="display:flex;justify-content:space-between;'
            'align-items:baseline;gap:12px;flex-wrap:wrap">'
            "<div>"
            '<div class="ledger-label">Bankruptcy risk score for '
            f"{html.escape(str(selected_record))}</div>"
            '<div class="ledger-value" style="font-size:34px">'
            f"{selected_result['Bankruptcy Risk Score (%)']:.2f}%</div>"
            "</div>"
            f'<span class="verdict {verdict_class}">'
            f"{html.escape(str(selected_result['Risk Status']))}</span>"
            "</div>"
            + _risk_band(
                selected_result["Bankruptcy Risk Score (%)"],
                threshold,
                flagged,
            )
            + "</div>",
            unsafe_allow_html=True,
        )

    try:

        explainer = load_shap_explainer()

        explanation = explainer(
            transformed_data[selected_index:selected_index + 1]
        )

        shap_values = explanation.values

        if isinstance(shap_values, list):
            shap_values = shap_values[-1]

        if shap_values.ndim == 3:
            shap_values = shap_values[:, :, -1]

        individual_values = shap_values[0]

        explanation_df = pd.DataFrame({
            "Feature": features,
            "Feature_Value": transformed_data[selected_index],
            "SHAP_Value": individual_values,
            "Absolute_SHAP": np.abs(individual_values)
        })

        explanation_df["Financial Indicator"] = (
            explanation_df["Feature"].map(FEATURE_NAMES)
            .fillna(explanation_df["Feature"])
        )

        top_features = explanation_df.sort_values(
            "Absolute_SHAP",
            ascending=False
        ).head(10).copy()

        top_features["Influence"] = np.where(
            top_features["SHAP_Value"] > 0,
            "Increases predicted risk",
            "Decreases predicted risk"
        )

        fig = px.bar(
            top_features.sort_values("SHAP_Value"),
            x="SHAP_Value",
            y="Financial Indicator",
            orientation="h",
            color="Influence",
            title="What drove this prediction",
            color_discrete_map={
                "Increases predicted risk": PALETTE["risk"],
                "Decreases predicted risk": PALETTE["sage"],
            },
            hover_data={"Feature": True, "Influence": False},
            labels={
                "SHAP_Value": "SHAP contribution",
                "Financial Indicator": ""
            }
        )
        fig.update_traces(
            hovertemplate=(
                "%{y}<br>%{customdata[0]}<br>"
                "SHAP contribution: %{x:.4f}<extra></extra>"
            ),
        )
        fig.add_vline(x=0, line_width=1, line_color="#B8AE9C")
        fig.update_layout(legend=dict(y=1.02))
        style_fig(fig, height=440, horizontal=True)
        fig.update_layout(title=dict(y=0.98), margin=dict(t=76))
        chart(fig)

        with st.expander("View contribution table"):
            st.dataframe(
                top_features[
                    [
                        "Feature",
                        "Financial Indicator",
                        "Feature_Value",
                        "SHAP_Value",
                        "Influence"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

        footnote(
            "Positive SHAP values push the model output towards "
            "bankruptcy risk. Negative values push it away from "
            "bankruptcy risk. SHAP values explain model behaviour, "
            "not financial causation."
        )

        footnote(
            "Feature values shown here are transformed values "
            "used by the model, not original financial ratios."
        )

    except Exception as error:

        st.error(
            f"Unable to generate individual SHAP explanation: {error}"
        )


def show_prediction_page():

    page_header(
        "Bankruptcy prediction",
        "Score company records with the XGBoost early-warning model using "
        "64 financial indicators. Upload your own file or start with the "
        "prepared sample records.",
    )

    upload_col, sample_col = st.columns([1.6, 1], gap="large")

    with upload_col:
        st.markdown(
            '<div class="sec-title" style="font-size:20px">'
            "Upload financial data</div>"
            '<div class="sec-sub" style="margin-bottom:10px">'
            "CSV with columns Attr1 to Attr64. An optional sample_id column "
            "is used as the record ID.</div>",
            unsafe_allow_html=True,
        )

        uploaded_file = st.file_uploader(
            "Upload financial data (CSV)",
            type=["csv"],
            label_visibility="collapsed",
            help=(
                "The CSV must contain the 64 Polish dataset financial "
                "indicators: Attr1 to Attr64, with matching definitions "
                "and units."
            )
        )

        predict_upload = st.button(
            "Generate predictions",
            type="primary",
            use_container_width=True,
            disabled=uploaded_file is None
        )

    with sample_col:
        st.markdown(
            '<div class="sec-title" style="font-size:20px">'
            "No file to hand?</div>"
            '<div class="sec-sub" style="margin-bottom:12px">'
            "Run the model on prepared sample records from the Polish test "
            "data to see how predictions and explanations look.</div>",
            unsafe_allow_html=True,
        )

        try_sample = st.button(
            "Try sample data",
            use_container_width=True
        )

    if predict_upload and uploaded_file is not None:

        try:
            uploaded_data = pd.read_csv(uploaded_file)
            st.write("DEBUG: Uploaded file shape:", uploaded_data.shape)
            st.write("DEBUG: First 5 uploaded records:")
            st.dataframe(uploaded_data.head())

            if uploaded_data.empty:
                st.error("The uploaded CSV contains no records.")
                return

            with st.spinner("Processing financial data..."):
                results, threshold, transformed_data = generate_predictions(
                    uploaded_data,
                    already_scaled=False
                )

            st.session_state["prediction_results"] = results
            st.session_state["prediction_threshold"] = threshold
            st.session_state["prediction_transformed_data"] = transformed_data

            status("Predictions generated for the uploaded file.")

        except Exception as error:
            st.error(f"Unable to process the uploaded file: {error}")
            return

    elif try_sample:

        try:
            sample_data = pd.read_csv(SAMPLE_PATH)

            with st.spinner("Generating sample predictions..."):
                results, threshold, transformed_data = generate_predictions(
                    sample_data,
                    already_scaled=True
                )

            st.session_state["prediction_results"] = results
            st.session_state["prediction_threshold"] = threshold
            st.session_state["prediction_transformed_data"] = transformed_data

            status("Predictions generated for the sample records.")

        except Exception as error:
            st.error(f"Unable to generate sample predictions: {error}")
            return

    if "prediction_results" in st.session_state:

        results = st.session_state["prediction_results"]
        threshold = st.session_state["prediction_threshold"]
        transformed_data = st.session_state["prediction_transformed_data"]

        display_results(results, threshold)

        show_shap_importance()

        _, _, _, _, features = load_model_artifacts()

        show_individual_shap(
            results,
            transformed_data,
            features
        )

    else:

        footnote(
            "Results, the score distribution and SHAP explanations will "
            "appear here after you generate predictions."
        )
