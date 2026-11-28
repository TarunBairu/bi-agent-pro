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
  ArrowRight
} from 'lucide-react';
import { workflowApi } from '../services/api';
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
  const { selectedDatasetId, activeWorkflow, triggerFullWorkflow, isWorkflowRunning } = useDataset();
  const [logs, setLogs] = useState([]);
  const [loadingLogs, setLoadingLogs] = useState(false);
  const [autoRefresh, setAutoRefresh] = useState(true);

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
