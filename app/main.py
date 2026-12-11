from ibbi_dashboard import show_ibbi_dashboard
import streamlit as st

from styles import apply_styles
from intro import show_introduction
from overview import show_overview
from prediction import show_prediction_page


# PAGE CONFIGURATION
st.set_page_config(
    page_title="Corporate Bankruptcy Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# NAVIGATION CALLBACK
def navigate_to(page_name):
    st.session_state["sidebar_nav"] = page_name


PAGES = [
    "Introduction",
    "Overview",
    "Bankruptcy Prediction",
    "Indian Insolvency Analytics"
]

# Material icons shown beside each navigation item
PAGE_ICONS = {
    "Introduction": ":material/auto_stories:",
    "Overview": ":material/dashboard:",
    "Bankruptcy Prediction": ":material/monitoring:",
    "Indian Insolvency Analytics": ":material/account_balance:",
}


# APPLY THEME
apply_styles()


# SIDEBAR
st.sidebar.markdown(
    '<div class="brand">'
    '<svg width="30" height="30" viewBox="0 0 30 30" fill="none" '
    'aria-hidden="true">'
    '<rect x="0.75" y="0.75" width="28.5" height="28.5" rx="6" '
    'fill="#23395B"/>'
    '<path d="M5 11l5 1.5 4.5 3 4 2.5 6.5 5" stroke="#FFFDF8" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M5 17.5h20" stroke="#B98B3E" stroke-width="1.4" '
    'stroke-dasharray="2.5 2.5"/>'
    '<circle cx="19.3" cy="17.5" r="2.2" fill="#B98B3E"/>'
    "</svg>"
    "<div>"
    '<div class="brand-name">Corporate Bankruptcy Analytics</div>'
    '<div class="brand-sub">Early warning system for corporate '
    "bankruptcy</div>"
    "</div>"
    "</div>",
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<div class="nav-label">Navigate</div>',
    unsafe_allow_html=True
)

page = st.sidebar.radio(
    "Select a module",
    PAGES,
    key="sidebar_nav",
    format_func=lambda name: f"{PAGE_ICONS[name]}  {name}",
    label_visibility="collapsed"
)

st.sidebar.markdown(
    '<div class="sidebar-foot">'
    "MBA, AI &amp; Data Science<br>"
    "Project prototype, version 1.0"
    "</div>",
    unsafe_allow_html=True
)


# PAGE ROUTING
if page == "Introduction":

    show_introduction(navigate_to)


elif page == "Overview":

    show_overview(navigate_to)


elif page == "Bankruptcy Prediction":

    show_prediction_page()


elif page == "Indian Insolvency Analytics":

    show_ibbi_dashboard()
