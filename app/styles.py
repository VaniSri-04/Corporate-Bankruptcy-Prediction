
"""
Visual theme for the Corporate Bankruptcy Analytics app.

Contains:
- PALETTE: the colour tokens used across the interface and charts
- apply_styles(): injects the global CSS (called once from main.py)
- style_fig(): applies consistent Plotly styling to any figure

Only presentation lives here. No data, model or database logic.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.io as pio


# --------------------------------------------------
# COLOUR TOKENS
# --------------------------------------------------

PALETTE = {
    "paper": "#F6F2EA",      # warm cream page background
    "surface": "#FFFDF8",    # panels
    "sunk": "#EFE9DD",       # sidebar / recessed areas
    "ink": "#2A2D34",        # charcoal text
    "muted": "#6B6F78",      # secondary text
    "rule": "#E2DACB",       # hairlines and borders
    "navy": "#23395B",       # primary
    "slate": "#5E7A99",      # secondary data colour
    "sage": "#7E9A83",       # positive / lower risk
    "gold": "#B98B3E",       # accent / thresholds
    "risk": "#9A3B3B",       # potential risk alerts (muted oxblood)
}

# Categorical order used by charts with several series
CHART_SEQUENCE = [
    PALETTE["navy"],
    PALETTE["gold"],
    PALETTE["sage"],
    PALETTE["slate"],
    "#A98467",
    "#8C8FA6",
]

FONT_SANS = "Instrument Sans, Helvetica Neue, Arial, sans-serif"
FONT_SERIF = "Newsreader, Georgia, serif"


# --------------------------------------------------
# PLOTLY TEMPLATE
# --------------------------------------------------

def _register_plotly_template():

    template = go.layout.Template()

    template.layout = go.Layout(
        font=dict(family=FONT_SANS, size=13, color=PALETTE["ink"]),
        title=dict(
            font=dict(family=FONT_SERIF, size=19, color=PALETTE["ink"]),
            x=0.012,
            xanchor="left",
            y=0.97,
            yanchor="top",
        ),
        paper_bgcolor=PALETTE["surface"],
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=CHART_SEQUENCE,
        margin=dict(l=18, r=28, t=60, b=22),
        hoverlabel=dict(
            bgcolor=PALETTE["surface"],
            bordercolor=PALETTE["rule"],
            font=dict(family=FONT_SANS, size=13, color=PALETTE["ink"]),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.0,
            xanchor="left",
            x=0,
            title_text="",
            font=dict(size=12, color=PALETTE["muted"]),
        ),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showline=True,
            linecolor=PALETTE["rule"],
            ticks="",
            tickfont=dict(size=12, color=PALETTE["muted"]),
            title=dict(font=dict(size=12, color=PALETTE["muted"]), standoff=12),
            automargin=True,
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#ECE5D8",
            zeroline=False,
            showline=False,
            ticks="",
            tickfont=dict(size=12, color=PALETTE["muted"]),
            title=dict(font=dict(size=12, color=PALETTE["muted"]), standoff=12),
            automargin=True,
        ),
        bargap=0.32,
    )

    template.data.bar = [
        go.Bar(
            marker=dict(line=dict(width=0)),
            textfont=dict(family=FONT_SANS, size=12),
            cliponaxis=False,
        )
    ]

    pio.templates["distress"] = template
    pio.templates.default = "distress"


_register_plotly_template()


def style_fig(fig, height=None, horizontal=False):
    """Apply final, figure-specific polish on top of the template."""

    if height:
        fig.update_layout(height=height)

    if horizontal:
        # Category axis on the left, value grid running vertically
        fig.update_xaxes(showgrid=True, gridcolor="#ECE5D8", showline=False)
        fig.update_yaxes(showgrid=False, showline=False, ticksuffix="  ")

    fig.update_traces(
        selector=dict(type="bar"),
        textposition="outside",
    )

    # Plotly Express adds the column name as a legend title; drop it
    fig.update_layout(legend_title_text="")

    return fig


# Chart display options: keep the Plotly toolbar out of the way
CHART_CONFIG = {
    "displaylogo": False,
    "modeBarButtonsToRemove": [
        "lasso2d", "select2d", "autoScale2d", "toggleSpikelines"
    ],
}


# --------------------------------------------------
# GLOBAL CSS
# --------------------------------------------------

def apply_styles():
    p = PALETTE

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&display=swap');

    :root {{
        --paper: {p["paper"]};
        --surface: {p["surface"]};
        --sunk: {p["sunk"]};
        --ink: {p["ink"]};
        --muted: {p["muted"]};
        --rule: {p["rule"]};
        --navy: {p["navy"]};
        --slate: {p["slate"]};
        --sage: {p["sage"]};
        --gold: {p["gold"]};
        --risk: {p["risk"]};
        --serif: 'Newsreader', Georgia, serif;
        --sans: 'Instrument Sans', 'Helvetica Neue', Arial, sans-serif;
    }}

    /* ---------- base ---------- */

    html, body, .stApp, [class*="css"], .stMarkdown, button, input, textarea, select {{
        font-family: var(--sans);
    }}

    .stApp {{
        background: var(--paper);
        color: var(--ink);
    }}

    [data-testid="stHeader"] {{
        background: transparent;
    }}

    .block-container {{
        max-width: 1240px;
        padding-top: 2.6rem;
        padding-bottom: 4rem;
    }}

    h1, h2, h3, h4 {{
        font-family: var(--serif);
        color: var(--ink);
        font-weight: 500;
        letter-spacing: -0.01em;
    }}

    .stMarkdown p, .stMarkdown li {{
        color: var(--ink);
        line-height: 1.65;
    }}

    [data-testid="stCaptionContainer"], .stCaption {{
        color: var(--muted);
    }}

    *:focus-visible {{
        outline: 2px solid var(--gold) !important;
        outline-offset: 2px;
    }}

    /* ---------- sidebar ---------- */

    [data-testid="stSidebar"] {{
        background: var(--sunk);
        border-right: 1px solid var(--rule);
    }}

    [data-testid="stSidebar"] .block-container,
    [data-testid="stSidebarUserContent"] {{
        padding-top: 1.4rem;
    }}

    .brand {{
        display: flex;
        gap: 12px;
        align-items: flex-start;
        padding: 4px 2px 22px 2px;
        margin-bottom: 18px;
        border-bottom: 1px solid var(--rule);
    }}

    .brand svg {{
        flex: 0 0 auto;
        margin-top: 3px;
    }}

    .brand-name {{
        font-family: var(--serif);
        font-size: 21px;
        line-height: 1.15;
        color: var(--navy);
    }}

    .brand-sub {{
        font-size: 12.5px;
        color: var(--muted);
        margin-top: 4px;
        line-height: 1.4;
    }}

    .nav-label {{
        font-size: 12.5px;
        color: var(--muted);
        margin: 0 0 6px 4px;
    }}

    /* sidebar radio rendered as a navigation list.
       Selectors cover both older and newer Streamlit radio markup. */
    [data-testid="stSidebar"] [role="radiogroup"] {{
        gap: 2px;
        width: 100%;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] > div {{
        width: 100%;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label {{
        width: 100%;
        margin: 0;
        padding: 6px 12px;
        border-radius: 6px;
        border-left: 3px solid transparent;
        cursor: pointer;
        transition: background 120ms ease;
    }}

    /* hide the radio circle (older markup) */
    [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {{
        display: none;
    }}

    /* hide the radio circle (newer markup) */
    [data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child:not([data-testid="stMarkdownContainer"]) {{
        display: none;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label p {{
        font-size: 14.5px;
        color: #464A53;
        font-weight: 500;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label p span[role="img"] {{
        font-size: 19px;
        margin-right: 8px;
        color: #7A7E87;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {{
        background: rgba(35, 57, 91, 0.05);
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
        background: var(--surface);
        border-left-color: var(--gold);
        box-shadow: 0 1px 0 var(--rule);
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {{
        color: var(--navy);
        font-weight: 600;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p span[role="img"] {{
        color: var(--gold);
    }}

    .sidebar-foot {{
        margin-top: 28px;
        padding-top: 16px;
        border-top: 1px solid var(--rule);
        font-size: 12px;
        color: var(--muted);
        line-height: 1.7;
    }}

    /* ---------- page + section headers ---------- */

    .page-head {{
        padding-bottom: 18px;
        margin-bottom: 26px;
        border-bottom: 1px solid var(--rule);
    }}

    .page-kicker {{
        font-size: 13px;
        color: var(--gold);
        font-weight: 600;
        margin-bottom: 6px;
    }}

    .page-title {{
        font-family: var(--serif);
        font-size: clamp(30px, 3.4vw, 40px);
        line-height: 1.1;
        color: var(--ink);
        letter-spacing: -0.015em;
        margin: 0;
    }}

    .page-sub {{
        color: var(--muted);
        font-size: 15.5px;
        margin-top: 10px;
        max-width: 68ch;
        line-height: 1.6;
    }}

    .sec-head {{
        margin: 38px 0 14px 0;
    }}

    .sec-title {{
        font-family: var(--serif);
        font-size: 23px;
        color: var(--ink);
        line-height: 1.2;
    }}

    .sec-sub {{
        color: var(--muted);
        font-size: 14px;
        margin-top: 4px;
        max-width: 72ch;
    }}

    /* ---------- KPI ledger strip ---------- */

    .ledger {{
        display: grid;
        grid-template-columns: repeat(var(--cols, 4), minmax(0, 1fr));
        background: var(--surface);
        border: 1px solid var(--rule);
        border-radius: 8px;
        margin: 4px 0 10px 0;
    }}

    .ledger-cell {{
        padding: 18px 20px 18px 20px;
        border-left: 1px solid var(--rule);
        min-width: 0;
    }}

    .ledger-cell:first-child {{
        border-left: none;
    }}

    .ledger-label {{
        font-size: 13px;
        color: var(--muted);
        font-weight: 500;
    }}

    .ledger-value {{
        font-family: var(--serif);
        font-size: clamp(24px, 2.4vw, 32px);
        color: var(--navy);
        line-height: 1.15;
        margin-top: 6px;
        font-variant-numeric: lining-nums tabular-nums;
        overflow-wrap: anywhere;
    }}

    .ledger-note {{
        font-size: 12.5px;
        color: var(--muted);
        margin-top: 4px;
        line-height: 1.45;
    }}

    .ledger-cell.is-risk .ledger-value {{ color: var(--risk); }}
    .ledger-cell.is-good .ledger-value {{ color: #4F6E56; }}
    .ledger-cell.is-gold .ledger-value {{ color: #8E6A2C; }}

    @media (max-width: 900px) {{
        .ledger {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
        .ledger-cell:nth-child(odd) {{ border-left: none; }}
        .ledger-cell:nth-child(n+3) {{ border-top: 1px solid var(--rule); }}
    }}

    /* ---------- panels ---------- */

    .panel {{
        background: var(--surface);
        border: 1px solid var(--rule);
        border-radius: 8px;
        padding: 22px 24px;
        height: 100%;
    }}

    .panel-title {{
        font-family: var(--serif);
        font-size: 21px;
        line-height: 1.25;
        color: var(--ink);
        margin: 0 0 8px 0;
    }}

    .panel p, .panel li {{
        color: #4A4E57;
        font-size: 14.5px;
        line-height: 1.65;
        margin: 0 0 8px 0;
    }}

    .panel dl {{
        margin: 10px 0 0 0;
        display: grid;
        grid-template-columns: 112px 1fr;
        gap: 8px 14px;
        font-size: 14px;
    }}

    .panel dt {{ color: var(--muted); }}
    .panel dd {{ margin: 0; color: #3C4049; line-height: 1.55; }}

    .chip {{
        display: inline-block;
        font-size: 12.5px;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 999px;
        background: #E9E2D3;
        color: #5A4A2C;
        margin-bottom: 10px;
    }}

    .chip.navy {{ background: #E2E7EF; color: var(--navy); }}
    .chip.sage {{ background: #E3EBE3; color: #45614B; }}

    /* numbered process (genuine sequence) */
    .steps {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        border-top: 1px solid var(--rule);
    }}

    .step {{
        padding: 18px 20px 20px 0;
        border-bottom: 1px solid var(--rule);
    }}

    .step-n {{
        font-family: var(--serif);
        font-size: 15px;
        color: var(--gold);
    }}

    .step-t {{
        font-weight: 600;
        font-size: 15px;
        margin: 4px 0 4px 0;
        color: var(--ink);
    }}

    .step-d {{
        font-size: 14px;
        color: #555963;
        line-height: 1.55;
        max-width: 36ch;
    }}

    @media (max-width: 900px) {{
        .steps {{ grid-template-columns: 1fr; }}
    }}

    /* notes, insights, status */
    .note-list {{
        margin: 0;
        padding: 0;
        list-style: none;
    }}

    .note-list li {{
        position: relative;
        padding: 10px 0 10px 22px;
        border-bottom: 1px solid var(--rule);
        color: #4A4E57;
        font-size: 14.5px;
        line-height: 1.6;
    }}

    .note-list li:last-child {{ border-bottom: none; }}

    .note-list li::before {{
        content: "";
        position: absolute;
        left: 2px;
        top: 19px;
        width: 8px;
        height: 2px;
        background: var(--gold);
    }}

    .note-list li b {{ color: var(--ink); font-weight: 600; }}

    .status {{
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-size: 13px;
        color: #4A4E57;
        padding: 6px 12px 6px 10px;
        background: var(--surface);
        border: 1px solid var(--rule);
        border-radius: 999px;
        margin: 4px 0 14px 0;
    }}

    .status .dot {{
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--sage);
    }}

    .footnote {{
        font-size: 12.5px;
        color: var(--muted);
        line-height: 1.6;
        border-left: 2px solid var(--rule);
        padding: 2px 0 2px 12px;
        margin: 14px 0 4px 0;
        max-width: 90ch;
    }}

    /* risk band for one record */
    .riskbar {{
        position: relative;
        height: 10px;
        border-radius: 5px;
        background: linear-gradient(90deg, #DCE6DC 0%, #EFE6D3 50%, #EBD5D1 100%);
        margin: 34px 0 8px 0;
    }}

    .riskbar .fill {{
        position: absolute;
        left: 0; top: 0; bottom: 0;
        border-radius: 5px;
        background: var(--navy);
        opacity: 0.18;
    }}

    .riskbar .thr {{
        position: absolute;
        top: -6px; bottom: -6px;
        width: 2px;
        background: var(--gold);
    }}

    .riskbar .thr span {{
        position: absolute;
        bottom: 18px;
        left: -40px;
        width: 82px;
        text-align: center;
        font-size: 11.5px;
        color: #8E6A2C;
    }}

    .riskbar .pin {{
        position: absolute;
        top: 50%;
        width: 16px; height: 16px;
        margin: -8px 0 0 -8px;
        border-radius: 50%;
        border: 3px solid var(--surface);
        box-shadow: 0 0 0 1px var(--rule);
    }}

    .riskbar-scale {{
        display: flex;
        justify-content: space-between;
        font-size: 11.5px;
        color: var(--muted);
    }}

    .verdict {{
        display: inline-block;
        font-weight: 600;
        font-size: 13px;
        padding: 4px 11px;
        border-radius: 999px;
    }}

    .verdict.alert {{ background: #F1DEDA; color: var(--risk); }}
    .verdict.ok {{ background: #E1EAE1; color: #45614B; }}

    /* ---------- native widgets ---------- */

    div[data-testid="stButton"] button,
    div[data-testid="stDownloadButton"] button {{
        border-radius: 6px;
        font-weight: 600;
        min-height: 42px;
        border: 1px solid #CFC5B3;
        background: var(--surface);
        color: var(--navy);
        transition: background 120ms ease, border-color 120ms ease;
    }}

    div[data-testid="stButton"] button:hover,
    div[data-testid="stDownloadButton"] button:hover {{
        border-color: var(--navy);
        color: var(--navy);
        background: #FBF8F1;
    }}

    div[data-testid="stButton"] button[kind="primary"],
    div[data-testid="stDownloadButton"] button[kind="primary"] {{
        background: var(--navy);
        border-color: var(--navy);
        color: #FFFDF8;
    }}

    div[data-testid="stButton"] button[kind="primary"]:hover,
    div[data-testid="stDownloadButton"] button[kind="primary"]:hover {{
        background: #1A2C47;
        color: #FFFDF8;
    }}

    div[data-testid="stButton"] button:disabled {{
        opacity: 0.45;
    }}

    [data-testid="stFileUploaderDropzone"] {{
        background: var(--surface);
        border: 1px dashed #CBBFA9;
        border-radius: 8px;
    }}

    [data-testid="stTabs"] [role="tablist"] {{
        gap: 26px;
        border-bottom: 1px solid var(--rule);
    }}

    [data-testid="stTabs"] [role="tab"] p {{
        font-size: 15px;
        font-weight: 600;
    }}

    [data-testid="stTabs"] [role="tab"][aria-selected="true"] p {{
        color: var(--navy);
    }}

    /* main-area horizontal radios read as a segmented switch */
    .block-container [role="radiogroup"][aria-orientation="horizontal"],
    .block-container div[role="radiogroup"] {{
        gap: 18px;
    }}

    [data-testid="stDataFrame"] {{
        border: 1px solid var(--rule);
        border-radius: 8px;
    }}

    div[data-testid="stAlert"] {{
        border-radius: 8px;
    }}

    div[data-testid="stPlotlyChart"] {{
        background: var(--surface);
        border: 1px solid var(--rule);
        border-radius: 8px;
        overflow: hidden;
    }}

    hr {{
        border-color: var(--rule) !important;
    }}

    /* ---------- introduction ---------- */

    .intro {{
        display: grid;
        grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr);
        gap: 48px;
        align-items: center;
        padding: 10px 0 30px 0;
    }}

    .intro-title {{
        font-family: var(--serif);
        font-weight: 500;
        font-size: clamp(38px, 4.4vw, 60px);
        line-height: 1.02;
        letter-spacing: -0.025em;
        color: var(--navy);
        margin: 0 0 24px 0;
        padding: 0;
    }}

    .intro-title span {{
        display: block;
    }}

    .intro p {{
        font-size: 16.5px;
        line-height: 1.7;
        color: #464A53;
        max-width: 58ch;
        margin: 0 0 14px 0;
    }}

    .intro p.closing {{
        font-family: var(--serif);
        font-size: 20px;
        line-height: 1.45;
        color: var(--navy);
        margin-top: 22px;
        padding-left: 16px;
        border-left: 2px solid var(--gold);
    }}

    .signal {{
        background: var(--surface);
        border: 1px solid var(--rule);
        border-radius: 10px;
        padding: 18px 18px 12px 18px;
    }}

    .signal-cap {{
        display: flex;
        justify-content: space-between;
        font-size: 12.5px;
        color: var(--muted);
        margin-top: 8px;
    }}

    .signal svg {{ width: 100%; height: auto; display: block; }}

    .sig-line {{
        stroke-dasharray: 900;
        stroke-dashoffset: 900;
        animation: draw 2.8s cubic-bezier(.45,.05,.3,1) 0.3s forwards;
    }}

    .sig-area {{
        opacity: 0;
        animation: fadein 1.2s ease 2.4s forwards;
    }}

    .sig-mark {{
        opacity: 0;
        transform-box: fill-box;
        transform-origin: center;
        animation: fadein .5s ease 2.6s forwards;
    }}

    .sig-ring {{
        opacity: 0;
        transform-box: fill-box;
        transform-origin: center;
        animation: ring 2.4s ease-out 3.1s infinite;
    }}

    .sig-label {{
        opacity: 0;
        animation: fadein .6s ease 2.9s forwards;
    }}

    @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes fadein {{ to {{ opacity: 1; }} }}
    @keyframes ring {{
        0% {{ opacity: .55; transform: scale(1); }}
        100% {{ opacity: 0; transform: scale(3.2); }}
    }}

    @media (prefers-reduced-motion: reduce) {{
        .sig-line {{ animation: none; stroke-dashoffset: 0; }}
        .sig-area, .sig-mark, .sig-label {{ animation: none; opacity: 1; }}
        .sig-ring {{ animation: none; opacity: 0; }}
    }}

    .caps {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        border-top: 1px solid var(--rule);
        border-bottom: 1px solid var(--rule);
        margin: 18px 0 26px 0;
    }}

    .cap {{
        padding: 24px 26px 24px 26px;
        border-left: 1px solid var(--rule);
    }}

    .cap:first-child {{ border-left: none; padding-left: 0; }}

    .cap svg {{ display: block; margin-bottom: 14px; }}

    .cap-t {{
        font-family: var(--serif);
        font-size: 21px;
        color: var(--ink);
        margin-bottom: 6px;
    }}

    .cap-d {{
        font-size: 14.5px;
        color: #555963;
        line-height: 1.6;
    }}

    .cap-src {{
        font-size: 12.5px;
        color: var(--muted);
        margin-top: 10px;
    }}

    @media (max-width: 900px) {{
        .intro {{ grid-template-columns: 1fr; gap: 28px; }}
        .caps {{ grid-template-columns: 1fr; }}
        .cap {{ border-left: none; padding-left: 0; border-top: 1px solid var(--rule); }}
        .cap:first-child {{ border-top: none; }}
    }}

    .footer {{
        border-top: 1px solid var(--rule);
        padding-top: 16px;
        margin-top: 56px;
        color: var(--muted);
        font-size: 12px;
        line-height: 1.7;
    }}
    </style>
    """, unsafe_allow_html=True)
