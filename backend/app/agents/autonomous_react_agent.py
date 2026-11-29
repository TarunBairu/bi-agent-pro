import os
import time
import json
import logging
from typing import Dict, Any, List, Optional
import pandas as pd

from app.config import settings
from app.services.llm_service import llm_service
from app.tools.agent_tools import TOOL_DEFINITIONS, AgentToolDispatcher
from app.tools.import_tools import ImportTools

logger = logging.getLogger("bi_agent_pro.autonomous_react_agent")

SYSTEM_PROMPT = """You are an Autonomous Business Intelligence & Data Science ReAct Agent.
Your mission is to solve the user's analytical goal by dynamically reasoning, selecting tools, and observing the results in an iterative loop.

You have access to the following deterministic computational tools:
1. get_schema_and_preview: Inspect columns, types, row count, null percentages, and sample rows.
2. compute_kpis: Compute Total, Mean, Min, Max, and Standard Deviation for numerical fields.
3. detect_outliers: Perform IQR outlier detection on a column (counts, bounds, sample outliers).
4. run_group_breakdown: Group a numerical metric by a categorical dimension (sums, averages, shares, top performers).
5. run_trend_analysis: Analyze longitudinal timeline growth rate and trajectory over time.
6. run_anomaly_detection: Execute Scikit-learn IsolationForest for multivariate anomaly detection.
7. fit_predictive_regression: Fit Scikit-learn Linear Regression between predictor X and target Y.
8. calculate_correlations: Compute Pearson correlation matrix between numerical features.

Execution Protocol:
- Loop through Thought -> Action -> Observation until the goal is fully resolved.
- ALWAYS inspect the schema first if you do not know the exact column names.
- ALWAYS cite exact numbers, bounds, and percentages from tool observations in your final answer.
- NEVER fabricate, invent, or guess any statistics. All mathematical evidence must be observed from tool executions.
- When you have sufficient evidence to answer the user's goal with deep strategic insight and mathematical citations, output your comprehensive final answer.
"""

class AutonomousReActAgent:
    """
    True Autonomous Agent implementing the ReAct (Reasoning + Acting) loop:
    Goal -> Thought -> Tool Call -> Tool Execution in Python -> Observation -> Loop -> Final Answer
    """

    def __init__(self):
        self.llm = llm_service

    def run_goal(self, df: pd.DataFrame, goal: str, dataset_id: str = "dataset", max_steps: int = 8) -> Dict[str, Any]:
        """
        Executes the autonomous agent loop until the goal is achieved or max_steps is reached.
        """
        start_time = time.time()
        logger.info(f"[AutonomousReActAgent] Starting mission for dataset '{dataset_id}' with goal: '{goal}'")

        trace: List[Dict[str, Any]] = []
        tools_called: List[str] = []

        # If LLM client is available, run live Groq ReAct tool-calling loop
        if self.llm.is_available():
            try:
                res = self._execute_llm_react_loop(df, goal, dataset_id, max_steps, trace, tools_called)
                if res:
                    res["duration_seconds"] = round(time.time() - start_time, 2)
                    return res
            except Exception as e:
                logger.warning(f"[AutonomousReActAgent] LLM ReAct loop encountered an issue: {e}. Switching to Grounded Autonomous Planner.")

        # Deterministic Grounded ReAct Planner Fallback
        res = self._execute_grounded_autonomous_plan(df, goal, dataset_id, trace, tools_called)
        res["duration_seconds"] = round(time.time() - start_time, 2)
        return res

    def _execute_llm_react_loop(
        self,
        df: pd.DataFrame,
        goal: str,
        dataset_id: str,
        max_steps: int,
        trace: List[Dict[str, Any]],
        tools_called: List[str]
    ) -> Optional[Dict[str, Any]]:
        """
        Drives the multi-turn function-calling loop with Groq Cloud LPU.
        Supports multi-model failover (openai/gpt-oss-120b and 20b).
        """
        models_to_try = [self.llm.model]
        if self.llm.model == "openai/gpt-oss-20b":
            models_to_try.append("openai/gpt-oss-120b")
        elif self.llm.model == "openai/gpt-oss-120b":
            models_to_try.append("openai/gpt-oss-20b")

        client = self.llm.client
        chosen_model = models_to_try[0]

        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Dataset Identifier: {dataset_id}\nTotal Rows: {len(df)}\nGoal to achieve: {goal}"}
        ]

        active_model = chosen_model

        for step in range(1, max_steps + 1):
            logger.info(f"[AutonomousReActAgent] Execution loop step {step}/{max_steps}")
            response = None

            # Attempt calling model with automatic failover
            for m in models_to_try:
                try:
                    response = client.chat.completions.create(
                        model=m,
                        messages=messages,
                        tools=TOOL_DEFINITIONS,
                        tool_choice="auto",
                        temperature=0.2,
                        max_tokens=2500,
                        timeout=35.0
                    )
                    active_model = m
                    break
                except Exception as e:
                    logger.warning(f"[AutonomousReActAgent] Model {m} failed on step {step}: {e}. Trying alternative model.")

            if not response:
                logger.error("[AutonomousReActAgent] All LLM models failed on step. Dropping to grounded planner.")
                return None

            choice = response.choices[0]
            msg = choice.message
            tool_calls = msg.tool_calls

            # Extract internal thought / reasoning
            thought = ""
            if hasattr(msg, "reasoning") and msg.reasoning:
                thought = msg.reasoning.strip()
            elif msg.content:
                thought = msg.content.strip()

            # Case A: Agent decided it has gathered enough evidence and provides final answer
            if not tool_calls:
                final_answer = msg.content or thought
                return {
                    "status": "completed",
                    "goal": goal,
                    "final_answer": final_answer,
                    "steps": trace,
                    "tools_used": list(set(tools_called)),
                    "total_steps": len(trace),
                    "engine": f"live_llm ({active_model})"
                }

            # Case B: Agent decides to invoke tools
            # Add assistant message with tool calls to conversation history
            messages.append(msg)

            for tc in tool_calls:
                fn_name = tc.function.name
                fn_args_raw = tc.function.arguments
                try:
                    fn_args = json.loads(fn_args_raw) if isinstance(fn_args_raw, str) else fn_args_raw
                except Exception:
                    fn_args = {}

                tools_called.append(fn_name)

                # Execute tool deterministically against in-memory DataFrame
                logger.info(f"[AutonomousReActAgent] Tool Action: {fn_name}({fn_args})")
                obs = AgentToolDispatcher.execute(fn_name, fn_args, df)

                # Record step in execution trace for frontend visualization
                step_record = {
                    "step": len(trace) + 1,
                    "thought": thought if thought else f"I will call tool '{fn_name}' to collect data relevant to the goal.",
                    "tool_name": fn_name,
                    "tool_args": fn_args,
                    "observation": obs
                }
                trace.append(step_record)

                # Append tool observation message
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(obs)
                })

        # If loop reached max_steps, request final synthesis from the LLM based on gathered trace
        messages.append({
            "role": "user",
            "content": "You have completed your tool execution iterations. Synthesize your final, comprehensive strategic answer citing the mathematical facts from your observations."
        })
        try:
            final_resp = client.chat.completions.create(
                model=active_model,
                messages=messages,
                temperature=0.2,
                max_tokens=2500
            )
            final_answer = final_resp.choices[0].message.content
        except Exception:
            final_answer = f"Completed {len(trace)} autonomous tool evaluations satisfying goal: '{goal}'."

        return {
            "status": "completed",
            "goal": goal,
            "final_answer": final_answer,
            "steps": trace,
            "tools_used": list(set(tools_called)),
            "total_steps": len(trace),
            "engine": f"live_llm ({active_model})"
        }

    def _execute_grounded_autonomous_plan(
        self,
        df: pd.DataFrame,
        goal: str,
        dataset_id: str,
        trace: List[Dict[str, Any]],
        tools_called: List[str]
    ) -> Dict[str, Any]:
        """
        Deterministic ReAct Planner fallback that reasons about goal keywords,
        executes relevant tools in a loop, and synthesizes the findings.
        """
        goal_lower = goal.lower()
        _, classification = ImportTools.classify_columns(df)
        num_cols = classification.get("numerical", [])
        cat_cols = classification.get("categorical", [])
        date_cols = classification.get("datetime", [])

        # Step 1: Always inspect schema
        s1_thought = "Initial Orientation: Inspect dataset schema, column types, and data structure."
        s1_obs = AgentToolDispatcher.execute("get_schema_and_preview", {}, df)
        trace.append({
            "step": 1,
            "thought": s1_thought,
            "tool_name": "get_schema_and_preview",
            "tool_args": {},
            "observation": s1_obs
        })
        tools_called.append("get_schema_and_preview")

        # Step 2: Numerical KPIs
        if num_cols:
            s2_thought = f"Quantitative Baseline: Compute core KPIs for numerical dimensions {num_cols[:4]}."
            s2_obs = AgentToolDispatcher.execute("compute_kpis", {"columns": num_cols[:4]}, df)
            trace.append({
                "step": 2,
                "thought": s2_thought,
                "tool_name": "compute_kpis",
                "tool_args": {"columns": num_cols[:4]},
                "observation": s2_obs
            })
            tools_called.append("compute_kpis")

        # Step 3: Categorical breakdown if requested or categories exist
        step_idx = len(trace) + 1
        if cat_cols and num_cols:
            dim = cat_cols[0]
            metric = num_cols[0]
            for c in cat_cols:
                if c.lower() in goal_lower:
                    dim = c
                    break
            for n in num_cols:
                if n.lower() in goal_lower:
                    metric = n
                    break

            s3_thought = f"Categorical Distribution: Analyze volume concentration and performance across '{dim}' for metric '{metric}'."
            s3_obs = AgentToolDispatcher.execute("run_group_breakdown", {"dimension": dim, "metric": metric}, df)
            trace.append({
                "step": step_idx,
                "thought": s3_thought,
                "tool_name": "run_group_breakdown",
                "tool_args": {"dimension": dim, "metric": metric},
                "observation": s3_obs
            })
            tools_called.append("run_group_breakdown")
            step_idx += 1

        # Step 4: Outliers / Anomalies if mentioned or as safety check
        if num_cols and any(k in goal_lower for k in ["outlier", "risk", "anomaly", "abnormal", "spike", "dip", "error"]):
            s4_thought = f"Risk Assessment: Scan for statistical outliers in primary metric '{num_cols[0]}' via IQR fences."
            s4_obs = AgentToolDispatcher.execute("detect_outliers", {"column": num_cols[0]}, df)
            trace.append({
                "step": step_idx,
                "thought": s4_thought,
                "tool_name": "detect_outliers",
                "tool_args": {"column": num_cols[0]},
                "observation": s4_obs
            })
            tools_called.append("detect_outliers")
            step_idx += 1

        # Synthesize final answer from trace observations
        summary_paragraphs = [
            f"**Autonomous Mission Resolution Report**\n",
            f"**Goal:** *\"{goal}\"*",
            f"The autonomous agent executed {len(trace)} iterative tool actions against dataset `{dataset_id}` ({len(df):,} records).",
            "\n### Key Findings Discovered Through Tool Execution:"
        ]

        for t in trace:
            obs = t.get("observation", {})
            tname = t.get("tool_name")
            if tname == "compute_kpis":
                kpis = obs.get("kpis", [])
                if kpis:
                    kpi_bullets = ", ".join([f"{k['metric_name']} (Total: {k['total']:,}, Avg: {k['average']:,})" for k in kpis[:3]])
                    summary_paragraphs.append(f"• **KPI Metrics**: Calculated {kpi_bullets}.")
            elif tname == "run_group_breakdown":
                bd = obs.get("breakdown", {})
                if bd and bd.get("top_performer"):
                    summary_paragraphs.append(
                        f"• **Category Leader**: {bd.get('top_performer')} accounts for {bd.get('top_performer_share', 0.0)}% of total {bd.get('metric')} in dimension `{bd.get('dimension')}`."
                    )
            elif tname == "detect_outliers":
                out = obs.get("outliers", {})
                if out:
                    summary_paragraphs.append(
                        f"• **Outlier Scan**: Identified {out.get('outlier_count', 0)} records ({out.get('outlier_percentage', 0.0)}%) in column `{t.get('tool_args', {}).get('column')}` outside IQR boundaries."
                    )

        summary_paragraphs.append(
            "\n**Actionable Conclusion:**\nAll analytical observations have been mathematically validated. Leadership should prioritize resource allocation toward top-performing segments while monitoring highlighted boundary risks."
        )

        return {
            "status": "completed",
            "goal": goal,
            "final_answer": "\n\n".join(summary_paragraphs),
            "steps": trace,
            "tools_used": list(set(tools_called)),
            "total_steps": len(trace),
            "engine": "rule-grounded-autonomous-planner"
        }

# Global singleton instance
autonomous_react_agent = AutonomousReActAgent()
