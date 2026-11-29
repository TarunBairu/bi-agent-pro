import React, { useState, useEffect } from 'react';
import {
  Cpu,
  Clock,
  CheckCircle2,
  AlertCircle,
  Loader2,
  RefreshCw,
  Activity,
  Layers,
  ArrowRight,
  Sparkles,
  Play,
  Terminal,
  Wrench,
  Eye,
  ChevronDown,
  ChevronUp
} from 'lucide-react';
import { workflowApi, agentApi } from '../services/api';
import { useDataset } from '../context/DatasetContext';

const AGENT_CATALOG = [
  {
    key: 'Data Import Agent',
    name: 'Data Import Agent',
    role: 'Dataset Ingestion & Schema Discovery',
    description: 'Validates file extensions, inspects Excel sheets, classifies numerical/categorical/datetime types, and preserves immutable uploads.',
    tools: ['ImportTools.load_dataframe', 'ImportTools.classify_columns', 'ImportTools.extract_preview']
  },
  {
    key: 'Data Profiling Agent',
    name: 'Data Profiling Agent',
    role: 'Statistical Health & Hygiene Auditing',
    description: 'Computes descriptive statistics, Interquartile Range (IQR) bounds, missingness matrices, and Pearson correlations via Pandas and NumPy.',
    tools: ['ProfilingTools.calculate_numerical_statistics', 'ProfilingTools.detect_outliers_iqr', 'ProfilingTools.calculate_quality_score']
  },
  {
    key: 'Data Cleaning Agent',
    name: 'Data Cleaning Agent',
    role: 'Automated & Manual Remediation',
    description: 'Imputes null values via median/mode, drops duplicates, caps extreme outliers via IQR bounds, and exports cleaned CSV & Excel workbooks.',
    tools: ['CleaningTools.handle_missing_numerical', 'CleaningTools.remove_duplicates', 'CleaningTools.handle_outliers_iqr']
  },
  {
    key: 'Data Analysis Agent',
    name: 'Data Analysis Agent',
    role: 'Machine Learning & KPI Engine',
    description: 'Derives core KPIs, calculates group volume shares, detects multivariate anomalies via Scikit-learn IsolationForest, and models linear regressions.',
    tools: ['AnalysisTools.calculate_kpis', 'StandardScaler', 'IsolationForest', 'LinearRegression']
  },
  {
    key: 'Dashboard and Insights Agent',
    name: 'Dashboard & Insights Agent',
    role: 'Recharts Architect & Insight Generator',
    description: 'Synthesizes Recharts visual configurations and generates verified business recommendations backed by concrete mathematical citations.',
    tools: ['VisualizationTools.generate_kpi_cards', 'VisualizationTools.build_bar_chart_config', 'LLMService.generate_business_insights']
  },
  {
    key: 'Orchestrator Agent',
    name: 'Orchestrator Agent',
    role: 'Central Workflow Conductor',
    description: 'Coordinates end-to-end multi-agent execution, manages shared workflow states, verifies dependencies, and logs audit events to SQLite.',
    tools: ['WorkflowService.create_workflow', 'WorkflowService.log_agent_event', 'SharedWorkflowState']
  }
];

export const AgentMonitorPage = () => {
  const { selectedDatasetId, activeWorkflow, triggerFullWorkflow, triggerSupervisedWorkflow, isWorkflowRunning } = useDataset();
  const [logs, setLogs] = useState([]);
  const [loadingLogs, setLoadingLogs] = useState(false);
  const [autoRefresh, setAutoRefresh] = useState(true);

  // Supervisor Orchestrator State
  const [supervisorGoal, setSupervisorGoal] = useState('Analyze key revenue drivers and forecast next quarter; skip heavy cleaning.');
  const [supervisorLoading, setSupervisorLoading] = useState(false);
  const [supervisorError, setSupervisorError] = useState(null);

  // Autonomous ReAct Agent State
  const [reactGoal, setReactGoal] = useState('Identify our top volume driver, scan for outlier risks, and recommend operational actions.');
  const [reactLoading, setReactLoading] = useState(false);
  const [reactResult, setReactResult] = useState(null);
  const [reactError, setReactError] = useState(null);
  const [expandedSteps, setExpandedSteps] = useState({});

  const toggleStep = (stepIdx) => {
    setExpandedSteps((prev) => ({ ...prev, [stepIdx]: !prev[stepIdx] }));
  };

  const handleRunReAct = async (customGoal) => {
    const goalToRun = customGoal || reactGoal;
    if (!selectedDatasetId || !goalToRun.trim() || reactLoading) return;
    setReactLoading(true);
    setReactError(null);
    try {
      const res = await agentApi.runAutonomousAgent(selectedDatasetId, goalToRun.trim(), 6);
      setReactResult(res.data);
      const exp = {};
      res.data?.steps?.forEach((_, idx) => { exp[idx] = true; });
      setExpandedSteps(exp);
    } catch (err) {
      console.error('ReAct Agent failed:', err);
      setReactError(err.response?.data?.detail || err.message);
    } finally {
      setReactLoading(false);
    }
  };

  const handleRunSupervisor = async (customGoal) => {
    const goalToRun = customGoal || supervisorGoal;
    if (!selectedDatasetId || !goalToRun.trim() || supervisorLoading || isWorkflowRunning) return;
    setSupervisorLoading(true);
    setSupervisorError(null);
    try {
      await triggerSupervisedWorkflow(goalToRun.trim());
      await fetchLogs();
    } catch (err) {
      console.error('Supervised workflow failed:', err);
      setSupervisorError(err.response?.data?.detail || err.message);
    } finally {
      setSupervisorLoading(false);
    }
  };

  const fetchLogs = async () => {
    if (!activeWorkflow?.workflow_id) return;
    try {
      setLoadingLogs(true);
      const res = await workflowApi.logs(activeWorkflow.workflow_id);
      setLogs(res.data.logs || []);
    } catch (err) {
      console.error('Failed to load workflow logs:', err);
    } finally {
      setLoadingLogs(false);
    }
  };

  useEffect(() => {
    fetchLogs();
    let interval;
    if (autoRefresh) {
      interval = setInterval(() => {
        fetchLogs();
      }, 3000);
    }
    return () => clearInterval(interval);
  }, [activeWorkflow?.workflow_id, autoRefresh]);

  // Map execution events to agent catalog
  const getAgentStatus = (agentName) => {
    if (isWorkflowRunning && activeWorkflow?.current_agent === agentName) {
      return { status: 'running', label: 'Executing Task' };
    }
    const matchingLog = logs.slice().reverse().find((l) => l.agent_name.toLowerCase().includes(agentName.toLowerCase()) || agentName.toLowerCase().includes(l.agent_name.toLowerCase()));
    if (matchingLog) {
      return {
        status: matchingLog.status,
        label: matchingLog.status === 'completed' ? 'Completed' : matchingLog.status === 'failed' ? 'Failed' : 'Running',
        task: matchingLog.task,
        duration: matchingLog.duration_seconds,
        input: matchingLog.input_summary,
        output: matchingLog.output_summary,
        error: matchingLog.error_message
      };
    }
    return { status: 'idle', label: 'Idle / Ready' };
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Title Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 flex items-center">
            <Cpu className="w-5 h-5 mr-2.5 text-blue-600" />
            Agent Monitor & Real-Time Orchestration
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Live inspection of all six independent agents, execution durations, and persistent SQLite audit events.
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={() => setAutoRefresh(!autoRefresh)}
            className={`text-xs px-3 py-1.5 rounded-lg border font-medium transition-all ${
              autoRefresh
                ? 'bg-blue-50 text-blue-700 border-blue-200'
                : 'bg-white text-slate-600 border-slate-300'
            }`}
          >
            Auto-Refresh: {autoRefresh ? 'ON (3s)' : 'OFF'}
          </button>
          <button
            onClick={fetchLogs}
            disabled={loadingLogs}
            className="flex items-center text-xs font-medium bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 shadow-xs px-3 py-2 rounded-lg transition-all"
          >
            <RefreshCw className={`w-3.5 h-3.5 mr-1.5 ${loadingLogs ? 'animate-spin' : ''}`} />
            Refresh Logs
          </button>
        </div>
      </div>

      {/* Autonomous ReAct Agent Console */}
      <div className="bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 rounded-2xl p-6 text-white shadow-xl border border-indigo-500/30 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 border-b border-indigo-500/20 pb-4">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-indigo-500/20 border border-indigo-400/40 flex items-center justify-center text-indigo-300">
              <Sparkles className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h3 className="text-base font-bold text-white">Autonomous ReAct Agent Console</h3>
                <span className="px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider bg-emerald-500/20 text-emerald-400 border border-emerald-500/40">
                  Goal ➔ Thought ➔ Action ➔ Observation Loop
                </span>
              </div>
              <p className="text-xs text-slate-300 mt-0.5">
                Give the LLM any complex business or analytical goal. It will autonomously select and invoke Python tools in a loop until solved.
              </p>
            </div>
          </div>
          {reactResult && (
            <div className="flex items-center space-x-2 text-xs">
              <span className="px-2.5 py-1 rounded-lg bg-indigo-500/20 border border-indigo-500/40 text-indigo-300 font-mono">
                {reactResult.total_steps} loop steps
              </span>
              <span className="px-2.5 py-1 rounded-lg bg-emerald-500/20 border border-emerald-500/40 text-emerald-300 font-mono">
                {reactResult.duration_seconds}s
              </span>
            </div>
          )}
        </div>

        {/* Goal Input & Quick Action Pills */}
        <div className="space-y-3">
          <div className="flex flex-col sm:flex-row gap-3">
            <input
              type="text"
              value={reactGoal}
              onChange={(e) => setReactGoal(e.target.value)}
              placeholder="State your goal (e.g., 'Discover our top sales driver, scan for outlier risks, and recommend operational actions.')"
              className="flex-1 bg-slate-800/90 border border-indigo-500/40 rounded-xl px-4 py-2.5 text-xs text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-400 font-medium"
            />
            <button
              onClick={() => handleRunReAct()}
              disabled={reactLoading || !selectedDatasetId || !reactGoal.trim()}
              className={`px-5 py-2.5 rounded-xl text-xs font-bold transition-all flex items-center justify-center shrink-0 shadow-lg ${
                reactLoading || !selectedDatasetId || !reactGoal.trim()
                  ? 'bg-slate-700 text-slate-400 cursor-not-allowed'
                  : 'bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white shadow-indigo-500/25'
              }`}
            >
              {reactLoading ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin text-white" />
                  Agent Reasoning & Executing Loop...
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 mr-2 fill-white" />
                  Launch Autonomous Agent Loop
                </>
              )}
            </button>
          </div>

          {/* Quick Preset Goals */}
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <span className="text-[11px] text-slate-400 font-semibold">Quick Goals:</span>
            {[
              "Find the top revenue driver, check outlier risks, and recommend operational actions.",
              "Run multivariate IsolationForest and check if there are severe anomalies.",
              "Fit predictive linear regression and evaluate trend trajectory over time."
            ].map((preset, idx) => (
              <button
                key={idx}
                onClick={() => {
                  setReactGoal(preset);
                  handleRunReAct(preset);
                }}
                disabled={reactLoading || !selectedDatasetId}
                className="text-[11px] px-2.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 hover:text-white border border-slate-700 transition-all truncate max-w-xs"
              >
                {preset}
              </button>
            ))}
          </div>
        </div>

        {/* Error Notification */}
        {reactError && (
          <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center space-x-2">
            <AlertCircle className="w-4 h-4 shrink-0 text-rose-400" />
            <span>Autonomous agent error: {reactError}</span>
          </div>
        )}

        {/* Live ReAct Execution Trace & Steps */}
        {reactResult && (
          <div className="space-y-4 pt-2">
            {/* Final Answer Banner */}
            <div className="bg-slate-800/90 border border-emerald-500/40 rounded-xl p-5 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-emerald-400 uppercase tracking-wider flex items-center">
                  <CheckCircle2 className="w-4 h-4 mr-1.5" />
                  Autonomous Mission Complete: Final Strategic Answer
                </span>
                <span className="text-[10px] mono px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                  {reactResult.engine}
                </span>
              </div>
              <div className="text-xs text-slate-200 whitespace-pre-line leading-relaxed font-sans bg-slate-900/60 p-4 rounded-lg border border-slate-700">
                {reactResult.final_answer}
              </div>
            </div>

            {/* Step-by-Step Thought & Action Trace */}
            <div className="space-y-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center">
                <Terminal className="w-3.5 h-3.5 mr-1.5 text-indigo-400" />
                Live Tool-Calling Trace ({reactResult.steps?.length} Iterative Steps)
              </h4>

              <div className="space-y-2.5">
                {reactResult.steps?.map((st, idx) => (
                  <div
                    key={idx}
                    className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 space-y-2 text-xs"
                  >
                    <div
                      onClick={() => toggleStep(idx)}
                      className="flex items-center justify-between cursor-pointer"
                    >
                      <div className="flex items-center space-x-2">
                        <span className="w-6 h-6 rounded-md bg-indigo-500/20 text-indigo-300 font-mono font-bold flex items-center justify-center text-[11px] border border-indigo-500/30">
                          {st.step}
                        </span>
                        <span className="font-semibold text-slate-200">
                          Tool: <code className="text-sky-300 bg-sky-950/60 px-1.5 py-0.5 rounded border border-sky-800/50">{st.tool_name}</code>
                        </span>
                      </div>
                      <div className="flex items-center space-x-2 text-slate-400">
                        <span className="text-[10px] font-mono">
                          {Object.keys(st.tool_args || {}).length} args
                        </span>
                        {expandedSteps[idx] ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                      </div>
                    </div>

                    {/* Agent Thought / Reasoning */}
                    {st.thought && (
                      <div className="bg-slate-950/70 p-2.5 rounded-lg border border-slate-800 text-slate-300 text-[11px]">
                        <span className="text-amber-400 font-bold uppercase text-[9px] block mb-0.5">
                          💭 Agent Thought & Reasoning:
                        </span>
                        {st.thought}
                      </div>
                    )}

                    {/* Expandable Action & Observation */}
                    {expandedSteps[idx] && (
                      <div className="space-y-2 pt-2 border-t border-slate-800 font-mono text-[11px]">
                        <div>
                          <span className="text-sky-400 text-[10px] uppercase font-bold block mb-1">
                            ⚙️ Invoked Arguments:
                          </span>
                          <pre className="bg-slate-950 p-2 rounded border border-slate-800 text-slate-300 overflow-x-auto">
                            {JSON.stringify(st.tool_args, null, 2)}
                          </pre>
                        </div>
                        <div>
                          <span className="text-emerald-400 text-[10px] uppercase font-bold block mb-1">
                            👁️ Deterministic Observation (from Python):
                          </span>
                          <pre className="bg-slate-950 p-2 rounded border border-slate-800 text-emerald-300 overflow-x-auto max-h-48">
                            {JSON.stringify(st.observation, null, 2)}
                          </pre>
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Master LLM Supervisor Orchestration Console */}
      <div className="bg-gradient-to-r from-blue-950 via-slate-900 to-indigo-950 rounded-2xl p-6 text-white shadow-xl border border-blue-400/30 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 border-b border-blue-400/20 pb-4">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-blue-500/20 border border-blue-400/40 flex items-center justify-center text-blue-300">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h3 className="text-base font-bold text-white">Master LLM Supervisor Orchestrator</h3>
                <span className="px-2 py-0.5 rounded-full text-[10px] font-bold uppercase tracking-wider bg-blue-500/20 text-blue-300 border border-blue-400/40">
                  Macro-Level Multi-Agent Planning & Supervision
                </span>
              </div>
              <p className="text-xs text-slate-300 mt-0.5">
                The Master Supervisor LLM reviews your strategic mission, dynamically plans which agents to execute or skip, coordinates the workflow, and synthesizes cross-agent findings.
              </p>
            </div>
          </div>
          {activeWorkflow?.supervisor_plan && (
            <div className="flex items-center space-x-2 text-xs">
              <span className="px-2.5 py-1 rounded-lg bg-blue-500/20 border border-blue-500/40 text-blue-200 font-mono">
                {activeWorkflow.supervisor_plan.stages?.length || 4} planned stages
              </span>
              <span className="px-2.5 py-1 rounded-lg bg-emerald-500/20 border border-emerald-500/40 text-emerald-300 font-mono">
                {activeWorkflow.total_duration_seconds ? `${activeWorkflow.total_duration_seconds}s` : 'Completed'}
              </span>
            </div>
          )}
        </div>

        {/* Goal Input & Quick Pills */}
        <div className="space-y-3">
          <div className="flex flex-col sm:flex-row gap-3">
            <input
              type="text"
              value={supervisorGoal}
              onChange={(e) => setSupervisorGoal(e.target.value)}
              placeholder="State your strategic mission for the Orchestrator (e.g., 'Analyze key revenue drivers and forecast next quarter; skip heavy cleaning.')"
              className="flex-1 bg-slate-800/90 border border-blue-400/40 rounded-xl px-4 py-2.5 text-xs text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-400 font-medium"
            />
            <button
              onClick={() => handleRunSupervisor()}
              disabled={supervisorLoading || isWorkflowRunning || !selectedDatasetId || !supervisorGoal.trim()}
              className={`px-5 py-2.5 rounded-xl text-xs font-bold transition-all flex items-center justify-center shrink-0 shadow-lg ${
                supervisorLoading || isWorkflowRunning || !selectedDatasetId || !supervisorGoal.trim()
                  ? 'bg-slate-700 text-slate-400 cursor-not-allowed'
                  : 'bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white shadow-blue-500/25'
              }`}
            >
              {supervisorLoading || isWorkflowRunning ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin text-white" />
                  Supervisor Planning & Coordinating Agents...
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 mr-2 fill-white" />
                  Deploy Supervised Multi-Agent Mission
                </>
              )}
            </button>
          </div>

          {/* Quick Mission Pills */}
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <span className="text-[11px] text-slate-400 font-semibold">Strategic Presets:</span>
            {[
              "Analyze key revenue drivers and forecast next quarter; skip heavy cleaning.",
              "Conduct rigorous data quality audit and isolate outlier anomalies.",
              "Generate complete executive dashboard with strategic recommendations.",
              "Clean dataset, compute KPIs, and create multidimensional breakdown."
            ].map((preset, pIdx) => (
              <button
                key={pIdx}
                onClick={() => {
                  setSupervisorGoal(preset);
                  handleRunSupervisor(preset);
                }}
                disabled={supervisorLoading || isWorkflowRunning}
                className="text-[11px] px-2.5 py-1 rounded-lg bg-blue-950/60 hover:bg-blue-800/70 border border-blue-500/30 text-blue-200 transition-all text-left"
              >
                {preset.split(';')[0]}
              </button>
            ))}
          </div>

          {supervisorError && (
            <div className="p-3 bg-red-950/60 border border-red-500/40 rounded-xl text-xs text-red-300 flex items-center">
              <AlertCircle className="w-4 h-4 mr-2 text-red-400 shrink-0" />
              <span>{supervisorError}</span>
            </div>
          )}
        </div>

        {/* Supervisor Plan & Meta-Synthesis Card */}
        {activeWorkflow?.supervisor_plan && (
          <div className="bg-slate-900/90 rounded-xl p-4 border border-blue-500/30 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-2">
              <div className="flex items-center space-x-2">
                <Sparkles className="w-4 h-4 text-amber-400" />
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-200">
                  Supervisor Dynamic Strategy & Plan
                </h4>
              </div>
              <span className="text-[10px] text-blue-400 font-mono font-medium truncate max-w-xs">
                Goal: "{activeWorkflow.user_goal || supervisorGoal}"
              </span>
            </div>

            <div className="text-xs text-slate-300 space-y-1">
              <p><span className="font-semibold text-white">Strategy:</span> {activeWorkflow.supervisor_plan.plan_summary}</p>
              <p><span className="font-semibold text-white">Rationale:</span> {activeWorkflow.supervisor_plan.reasoning}</p>
            </div>

            {/* Stages Table */}
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-2 pt-1">
              {activeWorkflow.supervisor_plan.stages?.map((stg, sIdx) => (
                <div key={sIdx} className="bg-slate-950/80 rounded-lg p-2.5 border border-slate-800 space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="text-[11px] font-bold text-white truncate">{stg.agent}</span>
                    <span className={`text-[9px] font-bold uppercase px-1.5 py-0.5 rounded ${
                      stg.action === 'execute'
                        ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40'
                        : 'bg-amber-500/20 text-amber-300 border border-amber-500/40'
                    }`}>
                      {stg.action}
                    </span>
                  </div>
                  <p className="text-[10px] text-slate-400 line-clamp-2">{stg.reason}</p>
                </div>
              ))}
            </div>

            {/* Meta-Synthesis Briefing */}
            {activeWorkflow?.supervisor_synthesis && (
              <div className="mt-3 pt-3 border-t border-slate-800 bg-gradient-to-br from-indigo-950/40 to-slate-950/60 p-3.5 rounded-lg border border-indigo-500/20">
                <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-400 block mb-1.5">
                  🏆 Executive Meta-Synthesis Briefing:
                </span>
                <div className="text-xs text-slate-200 whitespace-pre-line leading-relaxed">
                  {activeWorkflow.supervisor_synthesis.executive_summary}
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Multi-Agent Swarm Pipeline Flowchart */}
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4">
        <h3 className="text-sm font-bold text-slate-900 flex items-center">
          <Activity className="w-4 h-4 mr-2 text-cyan-600" />
          End-to-End Multi-Agent Pipeline Visualization
        </h3>

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
          {AGENT_CATALOG.map((agent, idx) => {
            const agentState = getAgentStatus(agent.name);
            return (
              <div
                key={agent.name}
                className={`p-3.5 rounded-xl border flex flex-col justify-between transition-all ${
                  agentState.status === 'running'
                    ? 'bg-blue-50/80 border-blue-400 shadow-xs'
                    : agentState.status === 'completed'
                    ? 'bg-emerald-50/60 border-emerald-200'
                    : agentState.status === 'failed'
                    ? 'bg-red-50/60 border-red-200'
                    : 'bg-slate-50 border-slate-200'
                }`}
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-[9px] font-bold uppercase text-slate-500 font-mono">
                      0{idx + 1}
                    </span>
                    <span
                      className={`text-[9px] font-bold uppercase px-1.5 py-0.5 rounded border ${
                        agentState.status === 'running'
                          ? 'bg-blue-100 text-blue-700 border-blue-300 animate-pulse'
                          : agentState.status === 'completed'
                          ? 'bg-emerald-100 text-emerald-800 border-emerald-200'
                          : agentState.status === 'failed'
                          ? 'bg-red-100 text-red-800 border-red-200'
                          : 'bg-white text-slate-600 border-slate-200'
                      }`}
                    >
                      {agentState.label}
                    </span>
                  </div>
                  <h4 className="text-xs font-semibold text-slate-900 leading-snug">
                    {agent.name}
                  </h4>
                </div>
                <div className="mt-3 pt-2 border-t border-slate-200/80 text-[10px] text-slate-500 font-mono">
                  {agentState.duration ? `${agentState.duration}s runtime` : 'Standby'}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Six Agents Detailed Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {AGENT_CATALOG.map((agent) => {
          const agentState = getAgentStatus(agent.name);
          return (
            <div
              key={agent.name}
              className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs space-y-3 flex flex-col justify-between"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-900 flex items-center">
                    <Cpu className="w-3.5 h-3.5 mr-1.5 text-blue-600" />
                    {agent.name}
                  </span>
                  <span
                    className={`text-[10px] font-semibold uppercase px-2 py-0.5 rounded border ${
                      agentState.status === 'running'
                        ? 'bg-blue-50 text-blue-700 border-blue-200'
                        : agentState.status === 'completed'
                        ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                        : 'bg-slate-100 text-slate-600 border-slate-200'
                    }`}
                  >
                    {agentState.label}
                  </span>
                </div>

                <p className="text-[11px] font-semibold text-slate-700">
                  {agent.role}
                </p>
                <p className="text-xs text-slate-600 leading-relaxed">
                  {agent.description}
                </p>

                {/* Available Tools */}
                <div className="pt-2">
                  <span className="text-[9px] uppercase tracking-wider font-semibold text-slate-500 block mb-1">
                    Equipped Tools & Models:
                  </span>
                  <div className="flex flex-wrap gap-1">
                    {agent.tools.map((t) => (
                      <span
                        key={t}
                        className="text-[10px] font-mono bg-slate-50 border border-slate-200 px-2 py-0.5 rounded text-slate-700"
                      >
                        {t}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              {/* Live Output/Input Summary Box */}
              {agentState.task && (
                <div className="pt-3 border-t border-slate-200 text-[11px] space-y-1 bg-slate-50 p-2.5 rounded-lg border border-slate-200">
                  <p className="text-slate-800 font-semibold truncate">
                    Task: {agentState.task}
                  </p>
                  {agentState.output && (
                    <p className="text-emerald-700 font-mono text-[10px] truncate">
                      Output: {agentState.output}
                    </p>
                  )}
                  {agentState.duration !== undefined && (
                    <p className="text-slate-500 font-mono text-[10px]">
                      Duration: {agentState.duration}s
                    </p>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Persistent SQLite Event Stream Table */}
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-bold text-slate-900 flex items-center">
            <Clock className="w-4 h-4 mr-2 text-indigo-600" />
            Backend Workflow Execution Audit Stream (SQLite)
          </h3>
          <span className="text-xs text-slate-500 font-mono">
            {logs.length} logged events
          </span>
        </div>

        {logs.length === 0 ? (
          <p className="text-xs text-slate-500 py-6 text-center">
            No execution logs found for current workflow. Click "Run Full AI Workflow" in the top bar to generate live events.
          </p>
        ) : (
          <div className="overflow-x-auto border border-slate-200 rounded-lg">
            <table className="w-full text-left text-xs whitespace-nowrap">
              <thead className="bg-slate-50 text-slate-700 border-b border-slate-200 uppercase text-[10px]">
                <tr>
                  <th className="py-2.5 px-3">Agent</th>
                  <th className="py-2.5 px-3">Task</th>
                  <th className="py-2.5 px-3">Status</th>
                  <th className="py-2.5 px-3">Duration</th>
                  <th className="py-2.5 px-3">Input Summary</th>
                  <th className="py-2.5 px-3">Output Summary</th>
                  <th className="py-2.5 px-3">Timestamp</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-mono">
                {logs.map((log) => (
                  <tr key={log.id} className="hover:bg-slate-50/80 transition-colors">
                    <td className="py-2.5 px-3 font-semibold text-slate-900">
                      {log.agent_name}
                    </td>
                    <td className="py-2.5 px-3 text-slate-700 font-sans">{log.task}</td>
                    <td className="py-2.5 px-3">
                      <span
                        className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${
                          log.status === 'completed'
                            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                            : 'bg-red-50 text-red-700 border border-red-200'
                        }`}
                      >
                        {log.status}
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-slate-600">{log.duration_seconds}s</td>
                    <td className="py-2.5 px-3 text-slate-500 truncate max-w-xs">{log.input_summary || '-'}</td>
                    <td className="py-2.5 px-3 text-cyan-700 font-semibold truncate max-w-xs">{log.output_summary || '-'}</td>
                    <td className="py-2.5 px-3 text-slate-500">
                      {log.created_at ? log.created_at.replace('T', ' ').substring(0, 19) : '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
