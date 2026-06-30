"""
PDF summary report generation using FPDF2.

Produces bytes suitable for st.download_button — no Streamlit dependency.
"""

from __future__ import annotations

import tempfile
from datetime import date
from pathlib import Path

from fpdf import FPDF


class FinanceReport(FPDF):
    """Simple branded PDF with a centered header on each page."""

    def header(self):
        self.set_font("Helvetica", "B", 16)
        self.cell(0, 10, "Personal Finance Summary", new_x="LMARGIN", new_y="NEXT", align="C")
        self.ln(3)


def build_summary_dict(
    metrics: dict,
    top_categories: list[dict],
    forecast: dict | None,
) -> dict:
    """Combine aggregator and forecaster outputs into one PDF-friendly dict."""
    return {
        "total_spend": metrics["total_spend"],
        "avg_monthly": metrics["avg_monthly"],
        "transaction_count": metrics["transaction_count"],
        "top_categories": top_categories,
        "forecast": forecast or {
            "predicted": 0.0,
            "std": 0.0,
            "low": 0.0,
            "high": 0.0,
        },
    }


def generate_pdf(summary: dict, chart_png: bytes | None = None) -> bytes:
    """Build a one-page PDF report; optionally embed a chart PNG."""
    pdf = FinanceReport()
    pdf.add_page()
    pdf.set_font("Helvetica", "", 11)

    pdf.cell(
        0,
        8,
        f"Report Date: {date.today().strftime('%B %d, %Y')}",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.cell(
        0,
        8,
        f"Total Spending: ${summary['total_spend']:,.2f}",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.cell(
        0,
        8,
        f"Average Monthly Spending: ${summary['avg_monthly']:,.2f}",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.cell(
        0,
        8,
        f"Transactions Analyzed: {summary['transaction_count']}",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Top 5 Spending Categories", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)

    if summary["top_categories"]:
        for row in summary["top_categories"]:
            pdf.cell(
                0,
                7,
                f"  {row['category']}: ${row['spend']:,.2f} ({row['pct']:.1f}%)",
                new_x="LMARGIN",
                new_y="NEXT",
            )
    else:
        pdf.cell(0, 7, "  No expense categories found.", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4)
    pred = summary["forecast"]
    pdf.cell(
        0,
        8,
        f"Next Month (est.): ${pred['predicted']:,.2f} (+/- ${pred['std']:,.2f})",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.cell(
        0,
        8,
        f"Estimated range: ${pred['low']:,.2f} - ${pred['high']:,.2f}",
        new_x="LMARGIN",
        new_y="NEXT",
    )

    if chart_png:
        pdf.ln(6)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Monthly Spending Chart", new_x="LMARGIN", new_y="NEXT")
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            tmp.write(chart_png)
            tmp_path = tmp.name
        try:
            pdf.image(tmp_path, w=170)
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    output = pdf.output()
    return bytes(output) if isinstance(output, (bytes, bytearray)) else output.encode("latin-1")
