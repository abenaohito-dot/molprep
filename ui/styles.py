"""
styles.py — Custom CSS for Scientific Dark-Mode UI
===================================================

Applies a clean, minimal scientific aesthetic to the Streamlit app.
Designed for desktop browsers used by computational chemistry researchers.

Design principles:
  - Dark background reduces eye strain during long sessions
  - Monospace fonts for numerical data (energy values, coordinates)
  - Subtle borders and shadows for visual hierarchy without clutter
  - Blue accent color consistent with scientific publishing conventions
"""

import streamlit as st


def apply_custom_css():
    """Inject custom CSS into the Streamlit app."""
    st.markdown("""
    <style>
    /* ── Import professional font ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    /* ── Global typography ── */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* ── Main app background ── */
    .stApp {
        background: linear-gradient(180deg, #0A0E14 0%, #0D1219 100%);
    }

    /* ── Header styling ── */
    .app-header {
        text-align: center;
        padding: 1.5rem 0 1rem 0;
        border-bottom: 1px solid rgba(59, 130, 246, 0.15);
        margin-bottom: 1.5rem;
    }
    .app-header h1 {
        font-size: 1.75rem;
        font-weight: 600;
        color: #E2E8F0;
        margin: 0;
        letter-spacing: -0.02em;
    }
    .app-header .subtitle {
        font-size: 0.85rem;
        color: #64748B;
        margin-top: 0.25rem;
        font-weight: 400;
    }

    /* ── Metric card for energy display ── */
    .metric-card {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.08) 0%, rgba(59, 130, 246, 0.03) 100%);
        border: 1px solid rgba(59, 130, 246, 0.2);
        border-radius: 10px;
        padding: 1.25rem;
        margin: 0.5rem 0;
    }
    .metric-card .metric-label {
        font-size: 0.75rem;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 500;
        margin-bottom: 0.25rem;
    }
    .metric-card .metric-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.5rem;
        font-weight: 600;
        color: #3B82F6;
    }
    .metric-card .metric-unit {
        font-size: 0.8rem;
        color: #64748B;
        font-weight: 400;
    }

    /* ── Info row for molecule properties ── */
    .info-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.5rem 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    }
    .info-row:last-child {
        border-bottom: none;
    }
    .info-label {
        font-size: 0.8rem;
        color: #64748B;
        font-weight: 500;
    }
    .info-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.85rem;
        color: #D1D5DB;
    }

    /* ── Status badges ── */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    .status-converged {
        background: rgba(34, 197, 94, 0.12);
        color: #22C55E;
        border: 1px solid rgba(34, 197, 94, 0.25);
    }
    .status-warning {
        background: rgba(245, 158, 11, 0.12);
        color: #F59E0B;
        border: 1px solid rgba(245, 158, 11, 0.25);
    }
    .status-error {
        background: rgba(239, 68, 68, 0.12);
        color: #EF4444;
        border: 1px solid rgba(239, 68, 68, 0.25);
    }

    /* ── Section headers ── */
    .section-header {
        font-size: 0.85rem;
        font-weight: 600;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin: 1.5rem 0 0.75rem 0;
        padding-bottom: 0.4rem;
        border-bottom: 1px solid rgba(148, 163, 184, 0.1);
    }

    /* ── Sidebar refinements ── */
    section[data-testid="stSidebar"] {
        background: #0D1219;
        border-right: 1px solid rgba(59, 130, 246, 0.1);
    }
    section[data-testid="stSidebar"] .stRadio > label {
        font-size: 0.85rem;
    }

    /* ── Download button styling ── */
    .stDownloadButton > button {
        width: 100%;
        background: rgba(59, 130, 246, 0.1);
        border: 1px solid rgba(59, 130, 246, 0.25);
        color: #93C5FD;
        transition: all 0.2s ease;
    }
    .stDownloadButton > button:hover {
        background: rgba(59, 130, 246, 0.2);
        border-color: rgba(59, 130, 246, 0.4);
    }

    /* ── Primary button (Optimize) ── */
    .stButton > button[kind="primary"],
    div.stButton > button[data-testid="stBaseButton-primary"] {
        background: linear-gradient(135deg, #2563EB 0%, #3B82F6 100%);
        border: none;
        font-weight: 600;
        letter-spacing: 0.02em;
        padding: 0.6rem 2rem;
        border-radius: 8px;
        transition: all 0.2s ease;
    }
    .stButton > button[kind="primary"]:hover,
    div.stButton > button[data-testid="stBaseButton-primary"]:hover {
        background: linear-gradient(135deg, #1D4ED8 0%, #2563EB 100%);
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
    }

    /* ── Viewer container ── */
    .viewer-container {
        background: #0D1219;
        border: 1px solid rgba(59, 130, 246, 0.12);
        border-radius: 10px;
        padding: 0.5rem;
        overflow: hidden;
    }

    /* ── Hide Streamlit branding ── */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* ── Expander styling ── */
    .streamlit-expanderHeader {
        font-size: 0.85rem;
        font-weight: 500;
        color: #94A3B8;
    }

    /* ── Monospace for code/data blocks ── */
    .mono {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.82rem;
    }
    </style>
    """, unsafe_allow_html=True)
