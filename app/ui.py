
"""
Small, reusable presentation helpers shared by every page.

These functions only render HTML/Streamlit elements.
They never touch the database, the model or any calculations.
"""

import html

import streamlit as st

from styles import CHART_CONFIG


def _esc(value):
    return html.escape(str(value))


def page_header(title, subtitle=None, kicker=None):
    """Top-of-page title block with a hairline underneath."""

    kicker_html = (
        f'<div class="page-kicker">{_esc(kicker)}</div>' if kicker else ""
    )
    sub_html = (
        f'<div class="page-sub">{subtitle}</div>' if subtitle else ""
    )

    st.markdown(
        f'<div class="page-head">{kicker_html}'
        f'<div class="page-title" role="heading" aria-level="1">{_esc(title)}</div>{sub_html}</div>',
        unsafe_allow_html=True,
    )


def section(title, subtitle=None):
    """Section heading with optional one-line description."""

    sub_html = f'<div class="sec-sub">{subtitle}</div>' if subtitle else ""

    st.markdown(
        f'<div class="sec-head"><div class="sec-title">{_esc(title)}</div>'
        f"{sub_html}</div>",
        unsafe_allow_html=True,
    )


def kpi_strip(items):
    """
    Render KPIs as one ruled strip instead of separate cards.

    items: list of dicts with keys
        label (str), value (str), note (str, optional),
        tone ("risk" | "good" | "gold", optional)
    """

    cells = []

    for item in items:
        tone = item.get("tone")
        tone_class = f" is-{tone}" if tone else ""
        note = item.get("note")
        note_html = (
            f'<div class="ledger-note">{_esc(note)}</div>' if note else ""
        )
        cells.append(
            f'<div class="ledger-cell{tone_class}">'
            f'<div class="ledger-label">{_esc(item["label"])}</div>'
            f'<div class="ledger-value">{_esc(item["value"])}</div>'
            f"{note_html}</div>"
        )

    st.markdown(
        f'<div class="ledger" style="--cols:{len(items)}">'
        + "".join(cells)
        + "</div>",
        unsafe_allow_html=True,
    )


def note_list(lines):
    """
    Ruled list for insights and notes.
    Lines may contain **bold** markdown, which is converted to <b>.
    """

    rendered = []

    for line in lines:
        safe = _esc(line)
        parts = safe.split("**")
        for i in range(1, len(parts), 2):
            parts[i] = f"<b>{parts[i]}</b>"
        rendered.append(f"<li>{''.join(parts)}</li>")

    st.markdown(
        f'<ul class="note-list">{"".join(rendered)}</ul>',
        unsafe_allow_html=True,
    )


def status(message):
    """Quiet confirmation line (used instead of a large green banner)."""

    st.markdown(
        f'<div class="status"><span class="dot"></span>{_esc(message)}</div>',
        unsafe_allow_html=True,
    )


def footnote(text):
    st.markdown(
        f'<div class="footnote">{_esc(text)}</div>',
        unsafe_allow_html=True,
    )


def chart(fig):
    """Display a Plotly figure with the shared toolbar configuration."""

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None,
        config=CHART_CONFIG,
    )
