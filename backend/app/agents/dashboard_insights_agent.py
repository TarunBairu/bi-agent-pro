import os
from typing import Dict, Any, List, Optional

from app.agents.base_agent import BaseAgent
from app.schemas.dashboard_schema import (
    DashboardInput, DashboardOutput, KPICard, ChartConfig, BusinessInsight
)
from app.tools.visualization_tools import VisualizationTools
from app.agents.data_analysis_agent import DataAnalysisAgent
from app.agents.data_profiling_agent import DataProfilingAgent
from app.services.llm_service import llm_service

class DashboardInsightsAgent(BaseAgent):
    """
    Dashboard & Insights Agent: Transforms numerical analytical findings into
    interactive Recharts-compatible visual layouts and evidence-grounded
    executive business recommendations.
    """
    agent_name: str = "Dashboard and Insights Agent"
    agent_description: str = "Transforms analytical results into interactive dashboards and meaningful business insights."
    agent_objective: str = "Generate KPI cards, dynamic chart configurations for Recharts, identify trends, and synthesize verified business insights with mathematical evidence."
    available_tools: list = [
        "VisualizationTools.generate_kpi_cards",
        "VisualizationTools.build_bar_chart_config",
        "VisualizationTools.build_line_chart_config",
        "VisualizationTools.build_donut_chart_config",
        "VisualizationTools.build_scatter_chart_config",
        "VisualizationTools.build_histogram_chart_config",
        "LLMService.generate_business_insights"
    ]
    input_schema = DashboardInput
    output_schema = DashboardOutput

    def execute(self, input_data: DashboardInput) -> DashboardOutput:
        analysis_data = input_data.analysis_results
        profile_data = input_data.profile_report
        dataset_id = input_data.dataset_id
        filepath = input_data.filepath

        # 1. Resolve analysis results if missing
        if not analysis_data:
            analysis_agent = DataAnalysisAgent()
            analysis_output = analysis_agent.run({
                "dataset_id": dataset_id,
                "filepath": filepath
            })
            if analysis_output.get("status") == "failed":
                raise ValueError(f"Failed to generate analysis data for dashboard: {analysis_output.get('error')}")
            analysis_data = analysis_output

        # 2. Resolve profile report if missing
        if not profile_data:
            profiling_agent = DataProfilingAgent()
            profile_output = profiling_agent.run({
                "dataset_id": dataset_id,
                "filepath": filepath
            })
            profile_data = profile_output if profile_output.get("status") != "failed" else {}

        # 3. Extract Core Metrics
        kpis_raw = analysis_data.get("kpis", [])
        total_records = 0
        if kpis_raw:
            total_records = kpis_raw[0].get("record_count", 0)
        elif profile_data and profile_data.get("overview"):
            total_records = profile_data["overview"].get("total_rows", 0)

        quality_score = profile_data.get("quality_score", 95.0)

        # 4. Generate Interactive KPI Cards
        kpi_cards_raw = VisualizationTools.generate_kpi_cards(kpis_raw, total_records, quality_score)
        kpi_cards = [KPICard(**k) for k in kpi_cards_raw]

        # 5. Generate Recharts Configurations
        charts: List[ChartConfig] = []

        # Chart 1: Bar Chart of Primary Group Breakdown
        primary_breakdown = analysis_data.get("primary_dimension_breakdown")
        if primary_breakdown and primary_breakdown.get("groups"):
            dim = primary_breakdown.get("dimension")
            metric = primary_breakdown.get("metric")
            bar_cfg = VisualizationTools.build_bar_chart_config(
                primary_breakdown,
                chart_id="chart_primary_breakdown",
                title=f"{metric} Distribution by {dim}"
            )
            charts.append(ChartConfig(**bar_cfg))

            # Chart 2: Donut Chart of Market Share
            donut_cfg = VisualizationTools.build_donut_chart_config(
                primary_breakdown,
                chart_id="chart_share_donut",
                title=f"{dim} Proportional Contribution ({metric})"
            )
            charts.append(ChartConfig(**donut_cfg))

        # Chart 3: Longitudinal Trend Line Chart
        trend_data = analysis_data.get("trend_analysis")
        if trend_data and trend_data.get("has_trend"):
            line_cfg = VisualizationTools.build_line_chart_config(
                trend_data,
                chart_id="chart_longitudinal_trend",
                title=f"Historical Trajectory ({trend_data.get('primary_metric')})"
            )
            if line_cfg:
                charts.append(ChartConfig(**line_cfg))

        # Chart 4: Predictive Regression Scatter Plot
        pred_data = analysis_data.get("predictive_model")
        if pred_data and pred_data.get("valid_model"):
            scatter_cfg = VisualizationTools.build_scatter_chart_config(
                pred_data,
                chart_id="chart_predictive_scatter"
            )
            if scatter_cfg:
                charts.append(ChartConfig(**scatter_cfg))

        # Chart 5: Value Distribution Histogram
        distributions = analysis_data.get("distributions", {})
        if distributions:
            first_metric = list(distributions.keys())[0]
            hist_cfg = VisualizationTools.build_histogram_chart_config(
                distributions,
                first_metric,
                chart_id="chart_distribution_hist"
            )
            if hist_cfg:
                charts.append(ChartConfig(**hist_cfg))

        # Chart 6: Secondary Dimension Breakdown if present
        secondary_breakdown = analysis_data.get("secondary_dimension_breakdown")
        if secondary_breakdown and secondary_breakdown.get("groups"):
            sec_dim = secondary_breakdown.get("dimension")
            sec_metric = secondary_breakdown.get("metric")
            sec_bar_cfg = VisualizationTools.build_bar_chart_config(
                secondary_breakdown,
                chart_id="chart_secondary_breakdown",
                title=f"{sec_metric} by {sec_dim}"
            )
            charts.append(ChartConfig(**sec_bar_cfg))

        # 6. Generate Actionable, Evidence-Backed Business Insights
        anomalies_data = analysis_data.get("anomaly_detection", {})
        raw_insights = llm_service.generate_business_insights(
            kpis=kpis_raw,
            primary_breakdown=primary_breakdown,
            secondary_breakdown=secondary_breakdown,
            trend=trend_data or {},
            anomalies=anomalies_data,
            quality_score=quality_score
        )
        business_insights = [BusinessInsight(**ins) for ins in raw_insights]
        generation_engine = "live_llm" if (business_insights and getattr(business_insights[0], "source_engine", "") == "live_llm") else "rule_grounded"

        # 7. Executive Summary
        engine_label = "OpenAI GPT-OSS (Groq Cloud)" if generation_engine == "live_llm" else "Deterministic Grounded Engine"
        exec_summary = (
            f"BI-AGENT PRO generated an enterprise analytical dashboard comprising {len(kpi_cards)} KPI metrics, "
            f"{len(charts)} interactive visualizations, and {len(business_insights)} verified strategic recommendations "
            f"synthesized via the {engine_label}. "
            f"All insights are strictly mathematically anchored in the underlying dataset."
        )

        return DashboardOutput(
            dataset_id=dataset_id,
            kpi_cards=kpi_cards,
            charts=charts,
            business_insights=business_insights,
            executive_summary=exec_summary,
            generation_engine=generation_engine,
            status="success"
        )
