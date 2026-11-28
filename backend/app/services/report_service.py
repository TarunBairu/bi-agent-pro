import os
import pandas as pd
from datetime import datetime
from typing import Dict, Any, Optional
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from app.config import settings

class ReportService:
    """
    Generates enterprise-grade downloadable analytics reports
    in both PDF (via ReportLab) and multi-tab Excel formats.
    """

    @staticmethod
    def generate_pdf_report(
        dataset_id: str,
        filename: str,
        profile_data: Optional[Dict[str, Any]] = None,
        cleaning_data: Optional[Dict[str, Any]] = None,
        analysis_data: Optional[Dict[str, Any]] = None,
        dashboard_data: Optional[Dict[str, Any]] = None,
        report_type: str = "complete"
    ) -> str:
        """
        Builds a styled multi-page PDF executive document.
        """
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        pdf_filename = f"BI_AGENT_PRO_{report_type.upper()}_{dataset_id}_{timestamp}.pdf"
        pdf_path = os.path.join(settings.REPORTS_DIR, pdf_filename)

        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=letter,
            rightMargin=40, leftMargin=40,
            topMargin=40, bottomMargin=40
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "DocTitle",
            parent=styles["Heading1"],
            fontSize=22,
            leading=26,
            textColor=colors.HexColor("#1E3A8A"),
            spaceAfter=6
        )
        subtitle_style = ParagraphStyle(
            "DocSubTitle",
            parent=styles["Normal"],
            fontSize=10,
            textColor=colors.HexColor("#64748B"),
            spaceAfter=15
        )
        heading_style = ParagraphStyle(
            "SectionHeading",
            parent=styles["Heading2"],
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#0F172A"),
            spaceBefore=12,
            spaceAfter=8
        )
        body_style = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#334155")
        )
        bold_style = ParagraphStyle(
            "BoldBody",
            parent=body_style,
            fontName="Helvetica-Bold"
        )

        elements = []

        # Header Banner
        elements.append(Paragraph("BI-AGENT PRO – Multi-Agent Analytics Platform", title_style))
        report_name = f"Executive {report_type.capitalize()} Analytics Report: {filename}"
        elements.append(Paragraph(f"{report_name} | Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}", subtitle_style))
        elements.append(Spacer(1, 10))

        # 1. Executive Summary
        if dashboard_data and dashboard_data.get("executive_summary"):
            elements.append(Paragraph("1. Executive Summary", heading_style))
            elements.append(Paragraph(dashboard_data["executive_summary"], body_style))
            elements.append(Spacer(1, 10))

        # 2. Key Performance Indicators
        if analysis_data and analysis_data.get("kpis"):
            elements.append(Paragraph("2. Key Performance Indicators", heading_style))
            kpi_table_data = [["Metric", "Total", "Average", "Maximum", "Minimum", "Records"]]
            for k in analysis_data["kpis"][:6]:
                kpi_table_data.append([
                    k.get("metric_name", ""),
                    f"{k.get('total', 0):,.2f}",
                    f"{k.get('average', 0):,.2f}",
                    f"{k.get('max', 0):,.2f}",
                    f"{k.get('min', 0):,.2f}",
                    f"{k.get('record_count', 0):,}"
                ])
            t = Table(kpi_table_data, colWidths=[110, 85, 85, 85, 85, 80])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
            ]))
            elements.append(t)
            elements.append(Spacer(1, 15))

        # 3. Data Hygiene & Cleaning Audit
        if cleaning_data and cleaning_data.get("comparison"):
            comp = cleaning_data["comparison"]
            elements.append(Paragraph("3. Data Cleaning & Transformation Audit", heading_style))
            clean_table_data = [
                ["Dimension", "Original Raw", "Cleaned / Ready", "Net Variation"],
                ["Total Records", str(comp.get("original_rows", 0)), str(comp.get("cleaned_rows", 0)), f"-{comp.get('rows_removed', 0)} duplicates removed"],
                ["Total Features", str(comp.get("original_columns", 0)), str(comp.get("cleaned_columns", 0)), f"-{comp.get('columns_removed', 0)} dropped"],
                ["Missing Data Cells", str(comp.get("original_missing_cells", 0)), str(comp.get("cleaned_missing_cells", 0)), f"+{comp.get('missing_cells_imputed_or_handled', 0)} imputed"]
            ]
            t_clean = Table(clean_table_data, colWidths=[130, 120, 120, 160])
            t_clean.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0F766E")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0FDFA")]),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
            ]))
            elements.append(t_clean)
            elements.append(Spacer(1, 15))

        # 4. Verified Business Insights & Recommendations
        if dashboard_data and dashboard_data.get("business_insights"):
            elements.append(Paragraph("4. Verified Strategic Business Insights", heading_style))
            for idx, ins in enumerate(dashboard_data["business_insights"][:4], 1):
                cat = ins.get("category", "General")
                impact = ins.get("impact_level", "Medium")
                title = ins.get("title", f"Insight {idx}")
                elements.append(Paragraph(f"<b>4.{idx} {title}</b> [{cat} | Impact: {impact}]", bold_style))
                elements.append(Paragraph(f"<b>Key Finding:</b> {ins.get('insight', '')}", body_style))
                elements.append(Paragraph(f"<b>Supporting Evidence:</b> {ins.get('evidence', '')}", body_style))
                elements.append(Paragraph(f"<b>Strategic Action:</b> {ins.get('actionable_recommendation', '')}", body_style))
                elements.append(Spacer(1, 8))

        doc.build(elements)
        return pdf_path

    @staticmethod
    def generate_excel_report(
        dataset_id: str,
        filename: str,
        cleaned_csv_path: Optional[str] = None,
        profile_data: Optional[Dict[str, Any]] = None,
        analysis_data: Optional[Dict[str, Any]] = None,
        dashboard_data: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Builds a multi-tab comprehensive Excel workbook with Data, KPIs, and Insights.
        """
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        xlsx_filename = f"BI_AGENT_PRO_COMPLETE_{dataset_id}_{timestamp}.xlsx"
        xlsx_path = os.path.join(settings.REPORTS_DIR, xlsx_filename)

        with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
            # Sheet 1: Cleaned Dataset
            if cleaned_csv_path and os.path.exists(cleaned_csv_path):
                df_clean = pd.read_csv(cleaned_csv_path)
                df_clean.to_excel(writer, sheet_name="CleanedData", index=False)

            # Sheet 2: KPIs & Analytics
            if analysis_data and analysis_data.get("kpis"):
                df_kpis = pd.DataFrame(analysis_data["kpis"])
                df_kpis.to_excel(writer, sheet_name="KPI_Metrics", index=False)

            # Sheet 3: Group Breakdowns
            if analysis_data and analysis_data.get("primary_dimension_breakdown"):
                groups = analysis_data["primary_dimension_breakdown"].get("groups", [])
                if groups:
                    df_groups = pd.DataFrame(groups)
                    df_groups.to_excel(writer, sheet_name="Primary_Breakdown", index=False)

            # Sheet 4: Strategic Business Insights
            if dashboard_data and dashboard_data.get("business_insights"):
                df_insights = pd.DataFrame(dashboard_data["business_insights"])
                df_insights.to_excel(writer, sheet_name="Business_Insights", index=False)

        return xlsx_path

report_service = ReportService()
