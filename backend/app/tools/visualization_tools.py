from typing import Dict, Any, List, Optional

class VisualizationTools:
    """
    Constructs dynamic, Recharts-ready visualization configurations
    and extracts evidence-based business insights from actual analytical calculations.
    """

    CHART_PALETTE = [
        "#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6",
        "#EC4899", "#14B8A6", "#F97316", "#6366F1", "#84CC16"
    ]

    @staticmethod
    def generate_kpi_cards(kpis: List[Dict[str, Any]], total_records: int, quality_score: float) -> List[Dict[str, Any]]:
        """
        Builds presentation-ready KPI cards with formatting, badges, and colors.
        """
        cards = []

        # 1. Volume Card
        cards.append({
            "id": "kpi_records",
            "title": "Total Records Analyzed",
            "value": f"{total_records:,}",
            "raw_value": total_records,
            "subtitle": "Analysis-ready dataset records",
            "badge": "Volume",
            "badge_color": "blue",
            "icon": "database"
        })

        # 2. Quality Score Card
        cards.append({
            "id": "kpi_quality",
            "title": "Data Hygiene Score",
            "value": f"{quality_score} / 100",
            "raw_value": quality_score,
            "subtitle": "Post-cleaning audit rating",
            "badge": "Quality",
            "badge_color": "emerald" if quality_score >= 80 else "amber",
            "icon": "shield-check"
        })

        # 3. Numerical Metrics Cards
        for k in kpis[:4]:
            metric_name = k.get("metric_name", "")
            total_val = k.get("total", 0.0)
            avg_val = k.get("average", 0.0)
            max_val = k.get("max", 0.0)

            # Determine appropriate display format
            is_financial = any(term in metric_name.lower() for term in ["sales", "profit", "revenue", "salary", "cost", "price"])
            prefix = "$" if is_financial else ""

            formatted_total = f"{prefix}{total_val:,.2f}" if abs(total_val) >= 1000 else f"{prefix}{total_val:.2f}"
            formatted_avg = f"{prefix}{avg_val:,.2f}" if abs(avg_val) >= 1000 else f"{prefix}{avg_val:.2f}"

            cards.append({
                "id": f"kpi_{metric_name.lower()}",
                "title": f"Total {metric_name}",
                "value": formatted_total,
                "raw_value": total_val,
                "subtitle": f"Mean: {formatted_avg} | Max: {prefix}{max_val:,.2f}",
                "badge": "Sum / Metric",
                "badge_color": "indigo",
                "icon": "trending-up"
            })

        return cards

    @staticmethod
    def build_bar_chart_config(group_data: Dict[str, Any], chart_id: str, title: str) -> Dict[str, Any]:
        """
        Generates Recharts-ready Bar Chart configuration for categorical group breakdowns.
        """
        groups = group_data.get("groups", [])
        dimension = group_data.get("dimension", "Category")
        metric = group_data.get("metric", "Metric")

        chart_data = []
        for idx, g in enumerate(groups[:8]):
            chart_data.append({
                "name": str(g.get("category", "")),
                "value": float(g.get("total", 0.0)),
                "average": float(g.get("mean", 0.0)),
                "count": int(g.get("count", 0)),
                "share": float(g.get("percentage_share", 0.0)),
                "fill": VisualizationTools.CHART_PALETTE[idx % len(VisualizationTools.CHART_PALETTE)]
            })

        return {
            "id": chart_id,
            "type": "bar",
            "title": title or f"{metric} by {dimension}",
            "description": f"Distribution of total {metric} across top {dimension} segments.",
            "x_axis_key": "name",
            "y_axis_key": "value",
            "data": chart_data,
            "series": [
                {"key": "value", "name": f"Total {metric}", "color": "#3B82F6"}
            ]
        }

    @staticmethod
    def build_line_chart_config(trend_data: Dict[str, Any], chart_id: str, title: str) -> Optional[Dict[str, Any]]:
        """
        Generates Recharts-ready Line/Area Chart configuration for longitudinal trends.
        """
        if not trend_data or not trend_data.get("has_trend"):
            return None

        timeline = trend_data.get("timeline", [])
        if not timeline:
            return None

        primary_metric = trend_data.get("primary_metric", "Metric")
        growth_rate = trend_data.get("growth_rate_percentage", 0.0)

        # Keys to plot
        sample_entry = timeline[0]
        numeric_keys = [k for k in sample_entry.keys() if k != "period"]

        series = []
        for idx, k in enumerate(numeric_keys[:2]):
            series.append({
                "key": k,
                "name": str(k),
                "color": VisualizationTools.CHART_PALETTE[idx]
            })

        return {
            "id": chart_id,
            "type": "line",
            "title": title or f"Longitudinal Trend of {primary_metric}",
            "description": f"Periodicity: {trend_data.get('periodicity')}. Growth rate across timeline: {growth_rate:+.1f}%.",
            "x_axis_key": "period",
            "y_axis_key": primary_metric,
            "data": timeline,
            "series": series
        }

    @staticmethod
    def build_donut_chart_config(group_data: Dict[str, Any], chart_id: str, title: str) -> Dict[str, Any]:
        """
        Generates Recharts-ready Donut/Pie Chart configuration for market share / proportion.
        """
        groups = group_data.get("groups", [])
        dimension = group_data.get("dimension", "Category")
        metric = group_data.get("metric", "Metric")

        chart_data = []
        for idx, g in enumerate(groups[:6]):
            chart_data.append({
                "name": str(g.get("category", "")),
                "value": float(g.get("total", 0.0)),
                "share": float(g.get("percentage_share", 0.0)),
                "fill": VisualizationTools.CHART_PALETTE[idx % len(VisualizationTools.CHART_PALETTE)]
            })

        return {
            "id": chart_id,
            "type": "donut",
            "title": title or f"{dimension} Market Share ({metric})",
            "description": f"Proportional contribution of {dimension} to total {metric}.",
            "data_key": "value",
            "name_key": "name",
            "data": chart_data
        }

    @staticmethod
    def build_scatter_chart_config(predictive_data: Optional[Dict[str, Any]], chart_id: str) -> Optional[Dict[str, Any]]:
        """
        Generates Recharts-ready Scatter Plot / Regression Line configuration.
        """
        if not predictive_data or not predictive_data.get("valid_model"):
            return None

        line_pts = predictive_data.get("regression_line", [])
        x_name = predictive_data.get("predictor_feature", "X")
        y_name = predictive_data.get("target_feature", "Y")
        r2 = predictive_data.get("r2_score", 0.0)

        return {
            "id": chart_id,
            "type": "scatter",
            "title": f"Bivariate Relationship: {x_name} vs {y_name}",
            "description": f"Linear model fit: R² = {r2:.2f}. {predictive_data.get('relationship_summary', '')}",
            "x_axis_key": "x",
            "y_axis_key": "y_pred",
            "data": line_pts,
            "series": [
                {"key": "y_pred", "name": f"Predicted {y_name}", "color": "#8B5CF6"}
            ]
        }

    @staticmethod
    def build_histogram_chart_config(distributions: Dict[str, Any], metric_name: str, chart_id: str) -> Optional[Dict[str, Any]]:
        """
        Generates Recharts-ready Histogram Bar Chart for value distributions.
        """
        bins_data = distributions.get(metric_name, [])
        if not bins_data:
            return None

        chart_data = []
        for idx, b in enumerate(bins_data):
            chart_data.append({
                "range": b.get("range", ""),
                "count": int(b.get("count", 0)),
                "percentage": float(b.get("percentage", 0.0)),
                "fill": "#3B82F6"
            })

        return {
            "id": chart_id,
            "type": "histogram",
            "title": f"Frequency Distribution: {metric_name}",
            "description": f"Distribution across 8 standard intervals.",
            "x_axis_key": "range",
            "y_axis_key": "count",
            "data": chart_data,
            "series": [
                {"key": "count", "name": "Frequency Count", "color": "#0284C7"}
            ]
        }
