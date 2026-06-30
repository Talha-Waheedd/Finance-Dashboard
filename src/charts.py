"""
Plotly figure builders — no Streamlit imports here.

Charts receive a dark_mode flag so the app can switch templates consistently.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

COLOR_PALETTE = [
    "#6200EE",
    "#03DAC6",
    "#BB86FC",
    "#018786",
    "#CF6679",
    "#3700B3",
    "#FF9800",
    "#4CAF50",
]

PRIMARY_COLOR = "#6200EE"


def _base_layout(fig: go.Figure, dark_mode: bool, title: str) -> go.Figure:
    template = "plotly_dark" if dark_mode else "plotly_white"
    fig.update_layout(
        title=title,
        template=template,
        font=dict(family="Roboto, sans-serif", size=14),
        margin=dict(l=40, r=40, t=50, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
    )
    return fig


def build_monthly_bar(monthly_df: pd.DataFrame, dark_mode: bool = False) -> go.Figure:
    """Bar chart of monthly spending (typically last 12 months)."""
    if monthly_df.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No expense data to display",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
        )
        return _base_layout(fig, dark_mode, "Monthly Spending")

    plot_df = monthly_df.copy()
    plot_df["month_label"] = plot_df["month"].dt.strftime("%b %Y")

    fig = px.bar(
        plot_df,
        x="month_label",
        y="spend",
        labels={"month_label": "Month", "spend": "Spending ($)"},
        color_discrete_sequence=[PRIMARY_COLOR],
    )
    return _base_layout(fig, dark_mode, "Monthly Spending")


def build_category_pie(
    category_series: pd.Series, dark_mode: bool = False
) -> go.Figure:
    """Pie chart of spending share by category."""
    if category_series.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No expense data to display",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
        )
        return _base_layout(fig, dark_mode, "Spending by Category")

    plot_df = category_series.reset_index()
    plot_df.columns = ["category", "spend"]

    fig = px.pie(
        plot_df,
        names="category",
        values="spend",
        color_discrete_sequence=COLOR_PALETTE,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return _base_layout(fig, dark_mode, "Spending by Category")


def build_cumulative_line(
    trend_df: pd.DataFrame, dark_mode: bool = False
) -> go.Figure:
    """Line chart of cumulative spending over time."""
    if trend_df.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No expense data to display",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
        )
        return _base_layout(fig, dark_mode, "Cumulative Spending Trend")

    plot_df = trend_df.copy()
    plot_df["month_label"] = plot_df["month"].dt.strftime("%b %Y")

    fig = px.line(
        plot_df,
        x="month_label",
        y="cumulative",
        markers=True,
        labels={"month_label": "Month", "cumulative": "Cumulative ($)"},
        color_discrete_sequence=["#03DAC6"],
    )
    return _base_layout(fig, dark_mode, "Cumulative Spending Trend")
