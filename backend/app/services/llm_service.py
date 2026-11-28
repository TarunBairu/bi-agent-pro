import os
import json
import logging
from typing import Optional, Dict, Any, List
from groq import Groq
from app.config import settings

logger = logging.getLogger("bi_agent_pro.llm_service")

class LLMService:
    """
    Centralized, resilient LLM integration service supporting Groq and OpenAI-compatible endpoints.
    Model: openai/gpt-oss-20b (or configurable via GROQ_MODEL).
    Follows strict safety principles:
    - Never receives raw or full datasets (only summaries and statistical metrics).
    - Never fabricates statistics (relies strictly on computed values).
    - Provides graceful local fallback if API key is unset or network fails.
    """

    def __init__(self):
        self.api_key = settings.GROQ_API_KEY or os.getenv("GROQ_API_KEY") or settings.OPENAI_API_KEY or os.getenv("OPENAI_API_KEY", "")
        self.model = settings.GROQ_MODEL or os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
        self.client = None

        if self.api_key and self.api_key.strip():
            try:
                # Groq natively hosts openai/gpt-oss-20b via its ultra-fast LPU inference
                self.client = Groq(api_key=self.api_key.strip())
                logger.info(f"LLM Service initialized with model: {self.model}")
            except Exception as e:
                logger.warning(f"Failed to initialize LLM client: {e}. Falling back to rule-based engine.")
                self.client = None
        else:
            logger.info("No API key provided. Operating in rule-grounded fallback mode.")

    def is_available(self) -> bool:
        return self.client is not None

    def generate_completion(self, system_prompt: str, user_prompt: str, temperature: float = 0.2, max_tokens: int = 1000) -> Optional[str]:
        if not self.is_available():
            return None

        # Automatic Groq failover: if 20b hits daily token rate limit (TPD 429), try 120b seamlessly
        models_to_try = [self.model]
        if self.model == "openai/gpt-oss-20b":
            models_to_try.append("openai/gpt-oss-120b")
        elif self.model == "openai/gpt-oss-120b":
            models_to_try.append("openai/gpt-oss-20b")

        for m in models_to_try:
            try:
                response = self.client.chat.completions.create(
                    model=m,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    timeout=30.0
                )
                content = response.choices[0].message.content
                if content and content.strip():
                    return content.strip()
            except Exception as e:
                logger.warning(f"Groq model {m} encountered an error ({type(e).__name__}): {e}. Attempting next engine.")

        return None

    def explain_data_profiling(self, overview: Dict[str, Any], duplicates: Dict[str, Any], quality_score: float, recommendations: List[str], columns_summary: List[Dict[str, Any]]) -> str:
        """
        Generates an executive narrative explaining the data quality profile in business terms.
        """
        system_prompt = (
            "You are a Senior Data Quality Engineer and Analytics Consultant. "
            "Explain dataset profiling findings in clear, professional executive language. "
            "Highlight strengths, critical hygiene gaps, and strategic cleaning priorities. "
            "DO NOT invent any statistics; strictly refer to the provided calculated numbers."
        )

        user_prompt = f"""
Dataset Health Metrics:
- Total Records: {overview.get('total_rows', 0)}
- Total Features: {overview.get('total_columns', 0)}
- Overall Data Quality Score: {quality_score} / 100
- Total Missing Cells: {overview.get('total_missing_cells', 0)} ({overview.get('missing_cells_percentage', 0)}%)
- Duplicate Records: {duplicates.get('duplicate_rows_count', 0)} ({duplicates.get('duplicate_percentage', 0)}%)
- Identified Cleaning Recommendations:
{chr(10).join(f"  * {r}" for r in recommendations)}

Top Feature Overview:
{json.dumps(columns_summary[:8], indent=2)}

Provide a concise, 3-paragraph executive overview:
1. Overall Data Health & Readiness Assessment
2. Key Quality Risks (Nulls, Duplicates, or Outliers)
3. Recommended Immediate Actions before Downstream Modeling
"""

        ai_response = self.generate_completion(system_prompt, user_prompt, temperature=0.2, max_tokens=500)
        if ai_response:
            return ai_response

        # Deterministic Grounded Fallback
        health_verdict = "Excellent" if quality_score >= 90 else "Good" if quality_score >= 75 else "Needs Remediation"
        recs_text = "\n".join([f"• {r}" for r in recommendations])
        return (
            f"**Executive Data Quality Summary (Grounded Analysis)**\n\n"
            f"The ingested dataset contains {overview.get('total_rows', 0):,} records across {overview.get('total_columns', 0)} features, "
            f"achieving an overall Data Quality Score of **{quality_score}/100** ({health_verdict}). "
            f"{overview.get('total_missing_cells', 0):,} missing data points were detected ({overview.get('missing_cells_percentage', 0)}% of all values), "
            f"along with {duplicates.get('duplicate_rows_count', 0)} duplicate rows ({duplicates.get('duplicate_percentage', 0)}%).\n\n"
            f"**Key Recommendations:**\n{recs_text}\n\n"
            f"Execution of standard cleaning procedures is recommended before generating predictive models and finalized executive dashboards."
        )

    def explain_data_cleaning(self, comparison: Dict[str, Any], operations_applied: List[Dict[str, Any]]) -> str:
        """
        Generates an executive narrative explaining the data cleaning remediation strategy and impact.
        """
        system_prompt = (
            "You are a Senior Data Governance and ETL Pipeline Architect. "
            "Explain the results of the data cleaning pipeline in professional executive terms. "
            "Highlight rows deduplicated, missing values imputed, outliers handled, and the operational value "
            "of these transformations for downstream analytics. "
            "DO NOT invent numbers; strictly cite the provided cleaning metrics."
        )

        user_prompt = f"""
Cleaning Metrics & Impact:
- Original Records: {comparison.get('original_rows', 0)} -> Cleaned Records: {comparison.get('cleaned_rows', 0)} ({comparison.get('rows_removed', 0)} rows removed)
- Original Missing Cells: {comparison.get('original_missing_cells', 0)} -> Remaining Missing: {comparison.get('cleaned_missing_cells', 0)}
- Handled / Imputed Missing Values: {comparison.get('missing_cells_imputed_or_handled', 0)}
- Total Operations Applied: {len(operations_applied)}
Operations Details:
{json.dumps(operations_applied[:6], indent=2)}

Provide a concise, 2-to-3 paragraph executive summary:
1. Executive Remediation Overview: What transformations were executed and why.
2. Hygiene Impact: How deduplication and median/mode imputation enhanced asset integrity.
3. Modeling Readiness: Why this cleaned asset is now certified for predictive modeling.
"""
        ai_response = self.generate_completion(system_prompt, user_prompt, temperature=0.2, max_tokens=1500)
        if ai_response:
            return ai_response

        # Grounded Fallback
        return (
            f"**Executive Data Remediation Briefing (Grounded Policy)**\n\n"
            f"Automated remediation processed {comparison.get('original_rows', 0):,} initial records. "
            f"Successfully deduplicated {comparison.get('rows_removed', 0):,} redundant rows and imputed {comparison.get('missing_cells_imputed_or_handled', 0):,} missing data points "
            f"using robust statistical strategies (median imputation for numerical distributions to avoid mean-shift distortion, and mode imputation for categorical attributes).\n\n"
            f"Applied {len(operations_applied)} total sanitization operations, leaving {comparison.get('cleaned_missing_cells', 0)} unresolved nulls. "
            f"The asset has achieved production-grade analytical readiness and is structurally verified for downstream trend regression, anomaly modeling, and interactive BI reporting."
        )

    def explain_data_analysis(self, kpis: List[Dict[str, Any]], primary_breakdown: Optional[Dict[str, Any]], trend: Dict[str, Any], anomalies: Dict[str, Any], predictive: Optional[Dict[str, Any]]) -> str:
        """
        Synthesizes statistical analytics, group breakdowns, trends, and anomalies into an executive brief.
        """
        system_prompt = (
            "You are a Principal Business Intelligence Architect and Analytics Director. "
            "Provide an insightful, rigorous business summary of the statistical data analysis. "
            "Highlight core KPI drivers, volume concentrations, trend direction, and anomalies. "
            "DO NOT fabricate or round numbers differently from the provided evidence."
        )

        user_prompt = f"""
Statistical Evidence:
- Key Performance Indicators:
{json.dumps(kpis[:4], indent=2)}

- Primary Group Breakdown:
{json.dumps(primary_breakdown, indent=2) if primary_breakdown else "N/A"}

- Trend Analysis:
{json.dumps(trend, indent=2) if trend else "N/A"}

- Anomaly Detection (IsolationForest):
Total Anomalies: {anomalies.get('total_anomalies', 0)} ({anomalies.get('anomaly_percentage', 0)}%)

- Predictive Modeling:
{json.dumps(predictive, indent=2) if predictive else "N/A"}

Write a 3-paragraph executive analytics summary:
1. Core Performance Overview & Primary Volume Drivers
2. Longitudinal Trends, Growth Patterns, and Group Disparities
3. Risk Exposure (Anomalies) and Predictive Takeaways
"""
        ai_response = self.generate_completion(system_prompt, user_prompt, temperature=0.2, max_tokens=500)
        if ai_response:
            return ai_response

        # Grounded Fallback
        kpi_lines = []
        for k in kpis[:3]:
            kpi_lines.append(f"• **{k.get('metric_name')}**: Total = {k.get('total', 0):,}, Avg = {k.get('average', 0):,}, Max = {k.get('max', 0):,}")
        kpi_text = "\n".join(kpi_lines)

        top_cat = primary_breakdown.get("top_performer") if primary_breakdown else "N/A"
        top_share = primary_breakdown.get("top_performer_share", 0.0) if primary_breakdown else 0.0
        dim_name = primary_breakdown.get("dimension", "dimension") if primary_breakdown else ""
        metric_name = primary_breakdown.get("metric", "metric") if primary_breakdown else ""

        trend_text = (
            f"Longitudinal analysis indicates a **{trend.get('growth_rate_percentage', 0)}%** change over the analyzed timeline for {trend.get('primary_metric')}."
            if trend.get("has_trend") else "No longitudinal time series was detected."
        )

        anomaly_text = f"IsolationForest flagged {anomalies.get('total_anomalies', 0)} anomalous records ({anomalies.get('anomaly_percentage', 0)}% of total volume) requiring operational audit."

        return (
            f"**Executive Analytics Brief (Grounded Analysis)**\n\n"
            f"Key metrics summary across the analyzed dataset:\n{kpi_text}\n\n"
            f"Performance breakdown by **{dim_name}** indicates that **{top_cat}** represents the dominant concentration with a **{top_share}%** share of total {metric_name}. {trend_text}\n\n"
            f"{anomaly_text}"
        )

    def generate_business_insights(self, kpis: List[Dict[str, Any]], primary_breakdown: Optional[Dict[str, Any]], secondary_breakdown: Optional[Dict[str, Any]], trend: Dict[str, Any], anomalies: Dict[str, Any], quality_score: float) -> List[Dict[str, Any]]:
        """
        Generates actionable, evidence-backed business insights from calculated results.
        Enforces: Every insight must cite its mathematical evidence.
        """
        system_prompt = (
            "You are an Executive Business Intelligence Advisor. "
            "Generate 3 to 5 high-impact, actionable business recommendations strictly based on calculated facts. "
            "For each insight, you MUST return a valid JSON array of objects with keys: "
            "id, title, insight, evidence, business_interpretation, actionable_recommendation, category, impact_level. "
            "DO NOT invent hypothetical numbers. Use the exact calculations provided."
        )

        user_prompt = f"""
Calculated Analytics Data:
- KPIs: {json.dumps(kpis[:4])}
- Primary Group Breakdown: {json.dumps(primary_breakdown) if primary_breakdown else "None"}
- Secondary Group Breakdown: {json.dumps(secondary_breakdown) if secondary_breakdown else "None"}
- Longitudinal Trend: {json.dumps(trend)}
- Anomalies: {json.dumps(anomalies)}
- Data Quality Score: {quality_score}

Return ONLY a JSON array of 3 to 4 insight objects matching this schema:
[
  {{
    "id": "insight_1",
    "title": "Title",
    "insight": "High-level discovery",
    "evidence": "Actual calculated numbers from above data",
    "business_interpretation": "Strategic meaning",
    "actionable_recommendation": "Prescriptive action to take",
    "category": "Growth" | "Risk" | "Efficiency" | "Concentration",
    "impact_level": "High" | "Medium" | "Strategic"
  }}
]
"""
        ai_response = self.generate_completion(system_prompt, user_prompt, temperature=0.2, max_tokens=2500)
        if ai_response:
            try:
                # Clean code fences if present
                clean_json = ai_response.strip()
                if clean_json.startswith("```json"):
                    clean_json = clean_json[7:]
                if clean_json.startswith("```"):
                    clean_json = clean_json[3:]
                if clean_json.endswith("```"):
                    clean_json = clean_json[:-3]
                clean_json = clean_json.strip()
                parsed = json.loads(clean_json)
                if isinstance(parsed, list) and len(parsed) > 0:
                    for item in parsed:
                        item["source_engine"] = "live_llm"
                    return parsed
            except Exception as e:
                logger.warning(f"Could not parse LLM insights JSON: {e}. Using grounded fallback.")

        # Grounded Deterministic Fallback Insights
        fallback_insights = []

        # Insight 1: Primary Group Concentration
        if primary_breakdown and primary_breakdown.get("top_performer"):
            top_cat = primary_breakdown.get("top_performer")
            top_share = primary_breakdown.get("top_performer_share", 0.0)
            dim = primary_breakdown.get("dimension")
            metric = primary_breakdown.get("metric")
            fallback_insights.append({
                "id": "insight_concentration",
                "title": f"Volume Concentration in {top_cat}",
                "insight": f"{top_cat} constitutes the highest volume driver within {dim}.",
                "evidence": f"{top_cat} accounts for {top_share}% of total {metric} across all {dim} categories.",
                "business_interpretation": f"A significant portion of organizational output relies on {top_cat}, indicating strong demand but also concentration dependency.",
                "actionable_recommendation": f"Scale operational best practices from {top_cat} while developing targeted diversification initiatives across lower-volume {dim} segments.",
                "category": "Concentration",
                "impact_level": "High"
            })

        # Insight 2: Longitudinal Trend
        if trend and trend.get("has_trend"):
            growth = trend.get("growth_rate_percentage", 0.0)
            metric = trend.get("primary_metric")
            direction = "positive expansion" if growth > 0 else "contraction"
            fallback_insights.append({
                "id": "insight_trend",
                "title": f"Timeline Trajectory: {metric} ({direction.title()})",
                "insight": f"Analysis over time reveals a {growth:+.1f}% shift in overall {metric}.",
                "evidence": f"Baseline to terminal period comparison demonstrates an aggregate net delta of {growth:+.1f}% across recorded time periods.",
                "business_interpretation": f"Longitudinal momentum is currently demonstrating a {direction} pattern, directly impacting forward operational targets.",
                "actionable_recommendation": f"Align staffing, inventory, and capacity planning with the observed {direction} trajectory to mitigate bottlenecks.",
                "category": "Growth" if growth > 0 else "Efficiency",
                "impact_level": "Strategic"
            })

        # Insight 3: Anomaly & Risk Exposure
        if anomalies and anomalies.get("total_anomalies", 0) > 0:
            cnt = anomalies.get("total_anomalies")
            pct = anomalies.get("anomaly_percentage")
            fallback_insights.append({
                "id": "insight_anomalies",
                "title": "Multivariate Anomaly Cluster Detected",
                "insight": f"IsolationForest flagged {cnt} records exhibiting significant behavioral deviation.",
                "evidence": f"{cnt} records ({pct}% of dataset) were identified by the multi-feature IsolationForest algorithm.",
                "business_interpretation": f"These records represent high-variance edge cases, potential data entry inaccuracies, or exceptional transaction spikes.",
                "actionable_recommendation": f"Conduct an immediate review of the flagged {cnt} outlier records to identify whether they reflect operational friction or high-value anomalies.",
                "category": "Risk",
                "impact_level": "Medium"
            })

        # Insight 4: Data Quality & Governance
        fallback_insights.append({
            "id": "insight_hygiene",
            "title": "Data Governance & Asset Quality",
            "insight": f"Dataset hygiene score evaluated at {quality_score} out of 100.",
            "evidence": f"Evaluation calculated across completeness, row uniqueness, and boundary conformity yields {quality_score}/100.",
            "business_interpretation": "Analytical outputs are grounded on verified datasets after standardized imputation and deduplication.",
            "actionable_recommendation": "Institutionalize source-level data validation rules at ingestion to sustain automated reporting reliability.",
            "category": "Efficiency",
            "impact_level": "Strategic"
        })

        for item in fallback_insights:
            item["source_engine"] = "rule_grounded"

        return fallback_insights

    def ask_dataset(self, df_sample: Dict[str, Any], columns: List[str], dtypes: Dict[str, str], user_query: str) -> Dict[str, Any]:
        """
        Conversational Copilot: Translates plain English business queries into safe,
        verifiable analytical answers with citations.
        """
        if self.is_available():
            system_prompt = (
                "You are an expert BI Data Analyst & Copilot. "
                "Answer the user's question about the dataset clearly, concisely, and accurately. "
                "You are provided with the dataset column names, inferred data types, and sample records. "
                "Cite specific numbers, categories, or trends where relevant. "
                "Keep answers professional, direct, and actionable (maximum 2-3 paragraphs)."
            )

            user_prompt = f"""
Dataset Columns and Types:
{json.dumps(dtypes, indent=2)}

Sample Data Preview (First 5 Rows):
{json.dumps(df_sample, indent=2)}

User Question:
"{user_query}"

Provide a clear, fact-grounded answer based strictly on this dataset schema and context:
"""
            ai_ans = self.generate_completion(system_prompt, user_prompt, temperature=0.2, max_tokens=400)
            if ai_ans:
                return {
                    "query": user_query,
                    "answer": ai_ans,
                    "model": self.model,
                    "mode": "live_llm"
                }

        # Deterministic Grounded Fallback if LLM is unavailable
        query_lower = user_query.lower()
        matched_cols = [c for c in columns if c.lower() in query_lower]
        
        answer_parts = [
            f"**Dataset Intelligence Response (Offline Grounded Mode)**",
            f"Regarding your query: *\"{user_query}\"*",
            f"The active dataset contains **{len(columns)} columns** ({', '.join(columns[:6])}{', ...' if len(columns) > 6 else ''})."
        ]
        
        if matched_cols:
            answer_parts.append(
                f"Identified direct feature match on: **{', '.join(matched_cols)}**. "
                f"These fields represent key analytical axes within your profiled dataset."
            )
        else:
            answer_parts.append(
                "You can query specific dimensions like regional breakdowns, revenue totals, top-performing categories, or outlier distributions."
            )
            
        answer_parts.append(
            "\n*Tip: Connect your API key in `.env` to unlock live open-domain reasoning via `openai/gpt-oss-20b`.*"
        )

        return {
            "query": user_query,
            "answer": "\n\n".join(answer_parts),
            "model": "rule-grounded-engine",
            "mode": "deterministic_fallback"
        }


# Global singleton
llm_service = LLMService()
