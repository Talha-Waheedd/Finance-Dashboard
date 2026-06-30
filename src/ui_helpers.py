"""
Streamlit UI helpers: theming, session state, and metric row rendering.
"""

from __future__ import annotations

import streamlit as st


def init_session_state() -> None:
    """Persist UI preferences across reruns without resetting on every interaction."""
    defaults = {
        "use_sample_data": True,
        "dark_mode": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def apply_dark_mode(enabled: bool) -> None:
    """Inject custom CSS when the sidebar dark-mode toggle is on."""
    if not enabled:
        return
    st.markdown(
        """
        <style>
        .stApp { background-color: #121212; color: #E0E0E0; }
        [data-testid="stSidebar"] { background-color: #1E1E1E; }
        [data-testid="stMetricValue"] { color: #BB86FC; }
        [data-testid="stMetricLabel"] { color: #B0B0B0; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_metrics_row(metrics: dict, forecast: dict | None) -> None:
    """Three headline cards: total spend, monthly average, next-month prediction."""
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Spending", f"${metrics['total_spend']:,.2f}")

    with col2:
        st.metric("Avg Monthly Spending", f"${metrics['avg_monthly']:,.2f}")

    with col3:
        if forecast:
            st.metric(
                "Predicted Next Month",
                f"${forecast['predicted']:,.2f}",
                help=f"Based on {forecast['window_used']}-month moving average",
            )
        else:
            st.metric("Predicted Next Month", "N/A")

    if forecast:
        st.caption(
            f"Estimated range: ${forecast['low']:,.2f} – ${forecast['high']:,.2f}"
        )
