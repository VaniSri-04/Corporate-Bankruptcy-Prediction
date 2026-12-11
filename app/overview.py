
import pandas as pd
import plotly.express as px
import streamlit as st

from styles import PALETTE, style_fig
from ui import page_header, section, kpi_strip, note_list, chart


# Figures below are the same values reported in the original Overview
# page. Nothing new is calculated here.

MODEL_METRICS = pd.DataFrame({
    "Metric": ["Recall", "ROC-AUC", "PR-AUC", "F1-score", "Precision"],
    "Value (%)": [92.93, 96.75, 69.88, 36.58, 22.77],
})


def show_overview(navigate_to):

    page_header(
        "Overview",
        "The datasets behind this project, how the prototype was built and "
        "how the selected bankruptcy model performed.",
    )

    # DATASET FIGURES
    section("Datasets at a glance")

    kpi_strip([
        {
            "label": "Polish financial records",
            "value": "43,004",
            "note": "Combined from five bankruptcy datasets",
        },
        {
            "label": "Financial indicators",
            "value": "64",
            "note": "Predictor variables used by the model",
        },
        {
            "label": "IBBI liquidation cases",
            "value": "2,758",
            "note": "Corporate debtor cases ending in liquidation",
        },
        {
            "label": "IBBI resolution cases",
            "value": "1,194",
            "note": "Corporate debtor cases yielding resolution plans",
        },
    ])

    # WHY THESE DATASETS
    section(
        "Why these datasets",
        "Two separate datasets, used for different analytical purposes.",
    )

    left, right = st.columns(2, gap="medium")

    with left:
        st.markdown(
            '<div class="panel">'
            '<span class="chip navy">Machine learning</span>'
            '<div class="panel-title">Polish bankruptcy dataset</div>'
            "<dl>"
            "<dt>Source</dt><dd>Polish companies bankruptcy financial "
            "datasets.</dd>"
            "<dt>Contains</dt><dd>Five datasets representing different "
            "bankruptcy prediction horizons, with 64 financial indicators "
            "and a bankruptcy class label.</dd>"
            "<dt>Why selected</dt><dd>Historical financial indicators with "
            "labelled outcomes, suitable for supervised machine learning "
            "and early-warning model development.</dd>"
            "<dt>Our approach</dt><dd>All five datasets are stored and "
            "analysed. The cleaned three-year dataset is the primary model "
            "dataset.</dd>"
            "</dl></div>",
            unsafe_allow_html=True,
        )

    with right:
        st.markdown(
            '<div class="panel">'
            '<span class="chip sage">Descriptive analytics</span>'
            '<div class="panel-title">Indian IBBI insolvency dataset</div>'
            "<dl>"
            "<dt>Source</dt><dd>Insolvency and Bankruptcy Board of India "
            "corporate debtor records.</dd>"
            "<dt>Contains</dt><dd>Two datasets covering liquidation cases "
            "and cases resulting in resolution plans.</dd>"
            "<dt>Why selected</dt><dd>Indian insolvency process information "
            "such as NCLT benches, admitted claims, creditor details and "
            "resolution values.</dd>"
            "<dt>Our approach</dt><dd>Used for SQL-based analysis and "
            "dashboards, not for training the bankruptcy prediction "
            "model.</dd>"
            "</dl></div>",
            unsafe_allow_html=True,
        )

    # PROJECT WORKFLOW (a genuine sequence, so it is numbered)
    section(
        "How the prototype was built",
        "The major stages completed, in order.",
    )

    stages = [
        ("Data preparation",
         "Inspected, cleaned and prepared five Polish datasets and two "
         "Indian IBBI datasets."),
        ("Database development",
         "Created MySQL tables and loaded 43,004 Polish and 3,952 IBBI "
         "records."),
        ("Model development",
         "Compared baseline and machine learning models and selected an "
         "XGBoost model."),
        ("Model evaluation",
         "Evaluated predictions using precision, recall, F1-score, ROC-AUC "
         "and PR-AUC."),
        ("Model interpretation",
         "Used SHAP to examine influential financial indicators and "
         "individual predictions."),
        ("Dashboard development",
         "Built this Streamlit interface to bring prediction and insolvency "
         "analytics together."),
    ]

    steps_html = "".join(
        f'<div class="step"><div class="step-n">{i:02d}</div>'
        f'<div class="step-t">{title}</div>'
        f'<div class="step-d">{text}</div></div>'
        for i, (title, text) in enumerate(stages, start=1)
    )

    st.markdown(
        f'<div class="steps">{steps_html}</div>',
        unsafe_allow_html=True,
    )

    # MODEL SNAPSHOT
    section(
        "Bankruptcy model snapshot",
        "XGBoost, evaluated on 2,084 held-out test records including 99 "
        "actual bankrupt companies.",
    )

    kpi_strip([
        {
            "label": "Recall",
            "value": "92.93%",
            "note": "92 of 99 bankrupt test records identified",
            "tone": "good",
        },
        {
            "label": "Precision",
            "value": "22.77%",
            "note": "About 23% of flagged records were bankrupt",
        },
        {
            "label": "ROC-AUC",
            "value": "96.75%",
        },
        {
            "label": "Decision threshold",
            "value": "0.11",
            "note": "Set low to prioritise catching bankruptcies",
            "tone": "gold",
        },
    ])

    chart_col, text_col = st.columns([1.35, 1], gap="large")

    with chart_col:
        fig = px.bar(
            MODEL_METRICS,
            x="Value (%)",
            y="Metric",
            orientation="h",
            text="Value (%)",
            title="Test-set evaluation metrics",
            labels={"Value (%)": "", "Metric": ""},
        )
        fig.update_traces(
            marker_color=[
                PALETTE["navy"], PALETTE["slate"], PALETTE["slate"],
                PALETTE["slate"], PALETTE["gold"],
            ],
            texttemplate="%{x:.2f}%",
            hovertemplate="%{y}: %{x:.2f}%<extra></extra>",
        )
        fig.update_xaxes(range=[0, 116], ticksuffix="%", tickvals=[0, 20, 40, 60, 80, 100])
        fig.update_yaxes(categoryorder="array",
                         categoryarray=MODEL_METRICS["Metric"][::-1])
        style_fig(fig, height=300, horizontal=True)
        chart(fig)

    with text_col:
        st.markdown(
            '<div class="panel">'
            '<div class="panel-title">Reading these results</div>'
            "<p>The 0.11 decision threshold prioritises identifying "
            "potential bankruptcies, which is why recall is high.</p>"
            "<p>The trade-off is false alarms: precision is 22.77%, and the "
            "F1-score is 36.58%. Treat the output as an early-warning signal, "
            "not a final bankruptcy decision.</p>"
            "</div>",
            unsafe_allow_html=True,
        )

    # HOW TO USE
    section("How to use this interface")

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        st.markdown(
            '<div class="panel" style="min-height:290px">'
            '<div class="panel-title">Bankruptcy prediction</div>'
            '<ol style="margin:4px 0 0 18px;padding:0">'
            "<li>Open the Bankruptcy Prediction module.</li>"
            "<li>Choose the prepared sample data or upload a compatible "
            "financial CSV.</li>"
            "<li>Run the prediction.</li>"
            "<li>Review bankruptcy probabilities and model explanations.</li>"
            "<li>Download the prediction results.</li>"
            "</ol></div>",
            unsafe_allow_html=True,
        )

        st.button(
            "Go to Bankruptcy Prediction",
            key="go_prediction",
            use_container_width=True,
            on_click=navigate_to,
            args=("Bankruptcy Prediction",)
        )

    with col2:
        st.markdown(
            '<div class="panel" style="min-height:290px">'
            '<div class="panel-title">Indian insolvency analytics</div>'
            '<ol style="margin:4px 0 0 18px;padding:0">'
            "<li>Open the Indian Insolvency Analytics module.</li>"
            "<li>Select liquidation or resolution analysis.</li>"
            "<li>Load data from MySQL or upload an IBBI file.</li>"
            "<li>Explore case counts and NCLT bench distributions.</li>"
            "<li>Examine admitted claims and creditor recovery.</li>"
            "</ol></div>",
            unsafe_allow_html=True,
        )

        st.button(
            "Go to Indian Insolvency Analytics",
            key="go_ibbi",
            use_container_width=True,
            on_click=navigate_to,
            args=("Indian Insolvency Analytics",)
        )

    # SCOPE AND LIMITATIONS
    section("Scope and limitations")

    note_list([
        "The bankruptcy model is trained on the Polish financial dataset; "
        "it is **not trained on Indian IBBI records**.",
        "The IBBI module performs descriptive analysis of Indian insolvency "
        "cases. **It does not predict bankruptcy.**",
        "The prediction upload is a prototype demonstration. Uploaded data "
        "must follow the same **64-feature format** and definitions used "
        "during model development.",
        "A bankruptcy risk prediction is an analytical warning, not proof "
        "that a company will become bankrupt.",
        "The Polish source records do not provide a reliable company "
        "identifier for confirming overlap across the five "
        "prediction-horizon files.",
    ])

    st.markdown(
        '<div class="footer">'
        "Corporate Bankruptcy Analytics. AI-Driven Early Warning System for "
        "Corporate Bankruptcy Prediction.<br>"
        "MBA, AI &amp; Data Science project prototype."
        "</div>",
        unsafe_allow_html=True,
    )
