
"""
Introduction (landing) page.

Pure presentation: headline, short narrative, an illustrative
early-warning signal graphic and entry points into the three modules.
"""

import streamlit as st


# Illustrative signal: a ratio weakening until it crosses a warning line.
# This is a drawing, not project data, and is labelled as such.
SIGNAL_SVG = (
    '<svg viewBox="0 0 520 250" role="img" '
    'aria-label="Illustration of a financial ratio declining over time '
    'until it crosses an early-warning threshold">'
    # grid
    '<g stroke="#ECE5D8" stroke-width="1">'
    '<line x1="20" y1="40" x2="505" y2="40"/>'
    '<line x1="20" y1="90" x2="505" y2="90"/>'
    '<line x1="20" y1="140" x2="505" y2="140"/>'
    '<line x1="20" y1="190" x2="505" y2="190"/>'
    "</g>"
    '<line x1="20" y1="222" x2="505" y2="222" stroke="#D8CFBE" stroke-width="1"/>'
    # period ticks
    '<g fill="#9A9DA5" font-size="11" font-family="Instrument Sans, sans-serif">'
    '<text x="20" y="240">Year 5</text>'
    '<text x="142" y="240">Year 4</text>'
    '<text x="264" y="240">Year 3</text>'
    '<text x="386" y="240">Year 2</text>'
    '<text x="470" y="240">Year 1</text>'
    "</g>"
    # threshold
    '<line x1="20" y1="160" x2="505" y2="160" stroke="#B98B3E" '
    'stroke-width="1.5" stroke-dasharray="5 5"/>'
    '<text x="22" y="153" fill="#8E6A2C" font-size="11.5" '
    'font-family="Instrument Sans, sans-serif">Early-warning threshold</text>'
    # area + line
    '<path class="sig-area" fill="#23395B" fill-opacity="0.06" '
    'd="M20,62 L70,56 L120,74 L170,68 L220,90 L270,98 L320,122 L370,146 '
    'L420,172 L470,196 L505,208 L505,222 L20,222 Z"/>'
    '<path class="sig-line" fill="none" stroke="#23395B" stroke-width="2.5" '
    'stroke-linejoin="round" stroke-linecap="round" '
    'd="M20,62 L70,56 L120,74 L170,68 L220,90 L270,98 L320,122 L370,146 '
    'L420,172 L470,196 L505,208"/>'
    # crossing marker
    '<circle class="sig-ring" cx="393" cy="160" r="6" fill="none" '
    'stroke="#9A3B3B" stroke-width="1.5"/>'
    '<circle class="sig-mark" cx="393" cy="160" r="5.5" fill="#9A3B3B" '
    'stroke="#FFFDF8" stroke-width="2"/>'
    '<g class="sig-label">'
    '<line x1="393" y1="152" x2="393" y2="112" stroke="#9A3B3B" stroke-width="1"/>'
    '<text x="399" y="110" fill="#9A3B3B" font-size="12.5" font-weight="600" '
    'font-family="Instrument Sans, sans-serif">Signal raised</text>'
    "</g>"
    "</svg>"
)


ICON_PREDICT = (
    '<svg width="30" height="30" viewBox="0 0 30 30" fill="none" '
    'stroke="#23395B" stroke-width="1.6" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<path d="M4 22a11 11 0 0 1 22 0"/>'
    '<path d="M15 22l6-7"/>'
    '<circle cx="15" cy="22" r="1.6" fill="#23395B"/>'
    '<path d="M7.5 15.5l1.4 1M22.5 15.5l-1.4 1M15 11v1.6" stroke="#B98B3E"/>'
    "</svg>"
)

ICON_RATIOS = (
    '<svg width="30" height="30" viewBox="0 0 30 30" fill="none" '
    'stroke="#23395B" stroke-width="1.6" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<path d="M5 25V15M10.5 25V9M16 25v-7"/>'
    '<circle cx="21.5" cy="13" r="4.5" stroke="#B98B3E"/>'
    '<path d="M24.8 16.3L27 18.5" stroke="#B98B3E"/>'
    '<path d="M4 25.5h20"/>'
    "</svg>"
)

ICON_INSOLVENCY = (
    '<svg width="30" height="30" viewBox="0 0 30 30" fill="none" '
    'stroke="#23395B" stroke-width="1.6" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">'
    '<path d="M4 11L15 5l11 6"/>'
    '<path d="M5 11h20"/>'
    '<path d="M8 14v8M13 14v8M17 14v8M22 14v8"/>'
    '<path d="M4 25h22" stroke="#B98B3E"/>'
    "</svg>"
)


def _capability(icon, title, text, source):
    return (
        f'<div class="cap">{icon}'
        f'<div class="cap-t">{title}</div>'
        f'<div class="cap-d">{text}</div>'
        f'<div class="cap-src">{source}</div></div>'
    )


def show_introduction(navigate_to):

    hero = (
        '<section class="intro">'
        "<div>"
        '<div class="intro-title" role="heading" aria-level="1">'
        'Corporate Bankruptcy Analytics</div>'
        '<div class="intro-tagline">'
        'See the signals. Understand the risk.'
        '</div>'
        "<p>Corporate financial distress rarely happens overnight. It develops "
        "through changing financial patterns, weakening liquidity and increasing "
        "obligations. Identifying these signals early can help businesses and "
        "analysts understand potential financial risks before they become "
        "critical.</p>"
        "<p>This platform brings together machine learning-based bankruptcy "
        "prediction, financial ratio analysis and Indian corporate insolvency "
        "insights. It combines the Polish corporate financial dataset with IBBI "
        "liquidation and resolution data to explore financial distress, "
        "insolvency trends and creditor recovery.</p>"
        '<p class="closing">From predicting financial distress to understanding '
        "insolvency outcomes — one integrated analytical workspace.</p>"
        "</div>"
        '<figure class="signal" style="margin:0">'
        f"{SIGNAL_SVG}"
        '<figcaption class="signal-cap">'
        "<span>Illustration: a weakening ratio crossing a warning line</span>"
        "</figcaption>"
        "</figure>"
        "</section>"
    )

    st.markdown(hero, unsafe_allow_html=True)

    capabilities = (
        '<div class="caps">'
        + _capability(
            ICON_PREDICT,
            "Bankruptcy prediction",
            "Score company records with an XGBoost early-warning model and "
            "flag those above the decision threshold.",
            "Polish corporate financial dataset",
        )
        + _capability(
            ICON_RATIOS,
            "Financial ratio analysis",
            "See which of the 64 financial indicators drive the model overall "
            "and for each individual record, using SHAP.",
            "Model explainability",
        )
        + _capability(
            ICON_INSOLVENCY,
            "Indian insolvency analytics",
            "Explore liquidation and resolution cases by NCLT bench, admitted "
            "claims and creditor recovery.",
            "IBBI liquidation and resolution data",
        )
        + "</div>"
    )

    st.markdown(capabilities, unsafe_allow_html=True)

    col1, col2, col3, _ = st.columns([1.15, 1.15, 1.25, 1.2], gap="small")

    with col1:
        st.button(
            "Start with the overview",
            key="intro_go_overview",
            type="primary",
            use_container_width=True,
            on_click=navigate_to,
            args=("Overview",),
        )

    with col2:
        st.button(
            "Run a prediction",
            key="intro_go_prediction",
            use_container_width=True,
            on_click=navigate_to,
            args=("Bankruptcy Prediction",),
        )

    with col3:
        st.button(
            "Explore insolvency data",
            key="intro_go_ibbi",
            use_container_width=True,
            on_click=navigate_to,
            args=("Indian Insolvency Analytics",),
        )
