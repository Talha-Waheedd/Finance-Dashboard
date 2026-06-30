"""
Personal Finance Dashboard — Streamlit entry point.

Run with: streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from src.aggregator import (
    category_totals,
    cumulative_trend,
    filter_by_categories,
    filter_by_date_range,
    monthly_spending,
    monthly_spending_last_n,
    summary_metrics,
    top_categories,
)
from src.categorizer import categorize_transactions, category_counts
from src.charts import (
    build_category_pie,
    build_cumulative_line,
    build_monthly_bar,
)
from src.forecaster import predict_next_month
from src.loader import LoaderError, MAX_FILE_SIZE_MB, load_csv, load_sample
from src.pdf_report import build_summary_dict, generate_pdf
from src.ui_helpers import apply_dark_mode, init_session_state, render_metrics_row


def load_data_from_sidebar() -> tuple[object, str | None]:
    """
    Handle sidebar upload vs sample data.

    Returns (dataframe or None, error_message or None).
    """
    use_sample = st.checkbox(
        "Use sample data",
        value=st.session_state.use_sample_data,
        help="Load bundled demo transactions when no file is uploaded.",
    )
    st.session_state.use_sample_data = use_sample

    uploaded = st.file_uploader(
        "Upload bank statement (CSV)",
        type=["csv"],
        help=f"Max recommended size: {MAX_FILE_SIZE_MB} MB",
    )

    if uploaded is not None:
        size_mb = uploaded.size / (1024 * 1024)
        if size_mb > MAX_FILE_SIZE_MB:
            st.warning(
                f"File is {size_mb:.1f} MB. Large files may be slow; "
                f"recommended max is {MAX_FILE_SIZE_MB} MB."
            )
        try:
            return load_csv(uploaded), None
        except LoaderError as exc:
            return None, str(exc)

    if use_sample:
        try:
            return load_sample(), None
        except LoaderError as exc:
            return None, str(exc)

    return None, None


def main() -> None:
    st.set_page_config(
        page_title="Finance Dashboard",
        page_icon="💰",
        layout="wide",
    )
    init_session_state()

    st.title("Personal Finance Dashboard")
    st.caption(
        "Upload a bank CSV or use sample data to explore spending, trends, and forecasts."
    )

    with st.sidebar:
        st.header("Settings")
        st.session_state.dark_mode = st.toggle("Dark mode", value=st.session_state.dark_mode)
        apply_dark_mode(st.session_state.dark_mode)

        st.divider()
        st.subheader("Data")
        df, load_error = load_data_from_sidebar()

        if load_error:
            st.error(load_error)

    if df is None:
        if not load_error:
            st.warning("Upload a CSV or enable **Use sample data** in the sidebar to get started.")
        return

    if df.empty:
        st.warning("No transactions to display.")
        return

    df = categorize_transactions(df)
    dark = st.session_state.dark_mode

    min_date = df["date"].min().date()
    max_date = df["date"].max().date()

    with st.sidebar:
        st.divider()
        st.subheader("Filters")
        date_range = st.date_input(
            "Date range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )

        all_categories = sorted(df["category"].unique().tolist())
        selected_categories = st.multiselect(
            "Categories",
            options=all_categories,
            default=all_categories,
        )

        st.divider()
        st.subheader("Category Breakdown")
        counts = category_counts(df)
        breakdown = counts.reset_index()
        breakdown.columns = ["Category", "Count"]
        st.dataframe(breakdown, use_container_width=True, hide_index=True)

    # Apply filters
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
        df = filter_by_date_range(df, start_date, end_date)

    df = filter_by_categories(df, selected_categories)

    if df.empty:
        st.info("No transactions match the current filters.")
        return

    monthly = monthly_spending(df)
    monthly_chart = monthly_spending_last_n(monthly, 12)
    cat_totals = category_totals(df)
    trend = cumulative_trend(monthly_chart)
    metrics = summary_metrics(df, monthly)
    forecast = predict_next_month(monthly)
    top_cats = top_categories(df, n=5)

    expenses_exist = metrics["expense_count"] > 0

    render_metrics_row(metrics, forecast if expenses_exist else None)

    if metrics["total_income"] > 0:
        st.caption(f"Total income in period: ${metrics['total_income']:,.2f}")

    if not expenses_exist:
        st.info("No expenses found in the selected data. Spending charts are hidden.")
        with st.expander("View transactions"):
            st.dataframe(df, use_container_width=True, hide_index=True)
        return

    tab_monthly, tab_categories, tab_trend = st.tabs(
        ["Monthly", "Categories", "Trend"]
    )

    with tab_monthly:
        fig_bar = build_monthly_bar(monthly_chart, dark_mode=dark)
        st.plotly_chart(fig_bar, use_container_width=True)

    with tab_categories:
        fig_pie = build_category_pie(cat_totals, dark_mode=dark)
        st.plotly_chart(fig_pie, use_container_width=True)

    with tab_trend:
        fig_line = build_cumulative_line(trend, dark_mode=dark)
        st.plotly_chart(fig_line, use_container_width=True)

    if forecast:
        st.info(
            "This forecast uses a simple moving average and does not account for "
            "seasonality, one-off purchases, or income changes. "
            "Use for rough planning only — not financial advice."
        )

    with st.expander("View transactions"):
        display_df = df.copy()
        display_df["date"] = display_df["date"].dt.strftime("%Y-%m-%d")
        st.dataframe(display_df, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Export")

    try:
        fig_for_pdf = build_monthly_bar(monthly_chart, dark_mode=False)
        chart_png = fig_for_pdf.to_image(
            format="png", width=800, height=400, engine="kaleido"
        )
    except Exception:
        chart_png = None

    summary = build_summary_dict(metrics, top_cats, forecast)
    pdf_bytes = generate_pdf(summary, chart_png=chart_png)

    st.download_button(
        label="Download PDF Summary",
        data=pdf_bytes,
        file_name="finance_summary.pdf",
        mime="application/pdf",
        type="primary",
    )


if __name__ == "__main__":
    main()
