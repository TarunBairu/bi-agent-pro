import React, { useState, useEffect } from 'react';
import {
  Database,
  Layers,
  Sparkles,
  TrendingUp,
  Cpu,
  CheckCircle2,
  Clock,
  ArrowRight,
  Loader2,
  FileSpreadsheet,
  GraduationCap,
  Users,
  ShoppingCart,
  Milk
} from 'lucide-react';
import { overviewApi, datasetApi } from '../services/api';
import { useDataset } from '../context/DatasetContext';
import { useNavigate } from 'react-router-dom';

const agentRoles = [
  { name: 'Data Import Agent', desc: 'Validates file structures, extracts schemas, and preserves raw datasets.' },
  { name: 'Data Profiling Agent', desc: 'Computes descriptive statistics, IQR outliers, nulls, and data hygiene scores.' },
  { name: 'Data Cleaning Agent', desc: 'Imputes missing cells, removes duplicate rows, and caps extreme outliers.' },
  { name: 'Data Analysis Agent', desc: 'Executes KPI derivations, group shares, IsolationForest, and linear regressions.' },
  { name: 'Dashboard & Insights Agent', desc: 'Generates Recharts specifications and evidence-grounded strategic insights.' },
  { name: 'Orchestrator Agent', desc: 'Coordinates the entire multi-agent swarm with shared state and event logs.' },
];

export const OverviewPage = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadingSample, setLoadingSample] = useState(null);
  const { refreshDatasets } = useDataset();
  const navigate = useNavigate();

  const fetchOverview = async () => {
    try {
      setLoading(true);
      const res = await overviewApi.stats();
      setStats(res.data);
    } catch (err) {
      console.error('Failed to load overview statistics:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOverview();
  }, []);

  const handleLoadSample = async (sampleName) => {
    try {
      setLoadingSample(sampleName);
      const res = await datasetApi.loadSample(sampleName);
      await refreshDatasets(res.data.dataset.dataset_id);
      await fetchOverview();
      navigate('/dashboard');
    } catch (err) {
      alert('Error loading sample: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoadingSample(null);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Hero Welcome Banner */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-blue-50 via-indigo-50/70 to-purple-50/50 border border-blue-200/80 p-8 shadow-xs">
        <div className="max-w-2xl">
          <span className="px-3 py-1 text-xs font-semibold uppercase tracking-wider rounded-full bg-blue-100 text-blue-700 border border-blue-200">
            Enterprise Generative AI Analytics
          </span>
          <h2 className="text-3xl font-extrabold text-slate-900 mt-3 tracking-tight">
            BI-AGENT PRO
          </h2>
          <p className="text-slate-600 text-sm mt-2 leading-relaxed">
            Autonomous multi-agent platform combining deterministic data science (Pandas, Scikit-learn) with Groq-powered generative intelligence to deliver end-to-end analytics, interactive dashboards, and verified strategic insights.
          </p>
        </div>

        {/* 1-Click Sample Ingestion Bar */}
        <div className="mt-6 pt-6 border-t border-slate-200/80 flex flex-wrap items-center gap-2.5">
          <span className="text-xs text-slate-500 font-semibold uppercase tracking-wider mr-1">
            Quick Ingest Sample Datasets:
          </span>
          <button
            onClick={() => handleLoadSample('ecommerce')}
            disabled={loadingSample !== null}
            className="flex items-center text-xs font-medium bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 shadow-xs px-3 py-1.5 rounded-lg transition-all"
          >
            {loadingSample === 'ecommerce' ? (
              <Loader2 className="w-3.5 h-3.5 mr-1.5 animate-spin text-amber-600" />
            ) : (
              <ShoppingCart className="w-3.5 h-3.5 mr-1.5 text-amber-600" />
            )}
            E-Commerce Orders (Retail)
          </button>
          <button
            onClick={() => handleLoadSample('dairy_excel')}
            disabled={loadingSample !== null}
            className="flex items-center text-xs font-medium bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 shadow-xs px-3 py-1.5 rounded-lg transition-all"
          >
            {loadingSample === 'dairy_excel' ? (
              <Loader2 className="w-3.5 h-3.5 mr-1.5 animate-spin text-teal-600" />
            ) : (
              <Milk className="w-3.5 h-3.5 mr-1.5 text-teal-600" />
            )}
            Dairy Farm Ops (3 Sheets)
          </button>
          <button
            onClick={() => handleLoadSample('sales')}
            disabled={loadingSample !== null}
            className="flex items-center text-xs font-medium bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 shadow-xs px-3 py-1.5 rounded-lg transition-all"
          >
            {loadingSample === 'sales' ? (
              <Loader2 className="w-3.5 h-3.5 mr-1.5 animate-spin text-blue-600" />
            ) : (
              <FileSpreadsheet className="w-3.5 h-3.5 mr-1.5 text-blue-600" />
            )}
            Sales (500 rows)
          </button>
          <button
            onClick={() => handleLoadSample('student')}
            disabled={loadingSample !== null}
            className="flex items-center text-xs font-medium bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 shadow-xs px-3 py-1.5 rounded-lg transition-all"
          >
            {loadingSample === 'student' ? (
              <Loader2 className="w-3.5 h-3.5 mr-1.5 animate-spin text-emerald-600" />
            ) : (
              <GraduationCap className="w-3.5 h-3.5 mr-1.5 text-emerald-600" />
            )}
            Students (350 rows)
          </button>
          <button
            onClick={() => handleLoadSample('employee')}
            disabled={loadingSample !== null}
            className="flex items-center text-xs font-medium bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 shadow-xs px-3 py-1.5 rounded-lg transition-all"
          >
            {loadingSample === 'employee' ? (
              <Loader2 className="w-3.5 h-3.5 mr-1.5 animate-spin text-purple-600" />
            ) : (
              <Users className="w-3.5 h-3.5 mr-1.5 text-purple-600" />
            )}
            Employees (400 rows)
          </button>
        </div>
      </div>

      {/* Overview Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Total Datasets
            </span>
            <div className="w-8 h-8 rounded-lg bg-blue-50 flex items-center justify-center text-blue-600">
              <Database className="w-4 h-4" />
            </div>
          </div>
          <p className="text-2xl font-bold text-slate-900 mt-2">
            {stats?.total_datasets ?? 0}
          </p>
          <p className="text-xs text-slate-500 mt-1">Uploaded and registered</p>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Records Analyzed
            </span>
            <div className="w-8 h-8 rounded-lg bg-emerald-50 flex items-center justify-center text-emerald-600">
              <Layers className="w-4 h-4" />
            </div>
          </div>
          <p className="text-2xl font-bold text-slate-900 mt-2">
            {stats?.total_records_analyzed?.toLocaleString() ?? 0}
          </p>
          <p className="text-xs text-slate-500 mt-1">Across all workspaces</p>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Completed Workflows
            </span>
            <div className="w-8 h-8 rounded-lg bg-cyan-50 flex items-center justify-center text-cyan-600">
              <CheckCircle2 className="w-4 h-4" />
            </div>
          </div>
          <p className="text-2xl font-bold text-slate-900 mt-2">
            {stats?.completed_workflows ?? 0}
          </p>
          <p className="text-xs text-slate-500 mt-1">
            Total launched: {stats?.total_workflows ?? 0}
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Agent Audit Events
            </span>
            <div className="w-8 h-8 rounded-lg bg-indigo-50 flex items-center justify-center text-indigo-600">
              <Cpu className="w-4 h-4" />
            </div>
          </div>
          <p className="text-2xl font-bold text-slate-900 mt-2">
            {stats?.total_agent_events ?? 0}
          </p>
          <p className="text-xs text-slate-500 mt-1">Persisted in SQLite</p>
        </div>
      </div>

      {/* Six Autonomous Agents Roster */}
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs">
        <h3 className="text-base font-bold text-slate-900 mb-4 flex items-center">
          <Cpu className="w-4 h-4 mr-2 text-blue-600" />
          Multi-Agent Architecture Roster
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {agentRoles.map((agent, idx) => (
            <div
              key={agent.name}
              className="bg-slate-50/70 border border-slate-200/90 rounded-xl p-4 flex flex-col justify-between hover:border-slate-300 hover:bg-slate-50 transition-all"
            >
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[10px] font-bold uppercase tracking-wider text-blue-700 bg-blue-100 border border-blue-200 px-2 py-0.5 rounded">
                    Agent 0{idx + 1}
                  </span>
                  <span className="flex items-center text-[11px] text-emerald-600 font-medium">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 mr-1.5"></span>
                    Ready
                  </span>
                </div>
                <h4 className="text-sm font-semibold text-slate-900">{agent.name}</h4>
                <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">
                  {agent.desc}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Recent Agent Execution Feed */}
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-base font-bold text-slate-900 flex items-center">
            <Clock className="w-4 h-4 mr-2 text-indigo-600" />
            Recent Agent Activity Stream
          </h3>
          <button
            onClick={() => navigate('/agents')}
            className="text-xs text-blue-600 hover:text-blue-700 flex items-center font-medium"
          >
            Live Monitor <ArrowRight className="w-3.5 h-3.5 ml-1" />
          </button>
        </div>

        {stats?.recent_agent_activity?.length === 0 ? (
          <p className="text-xs text-slate-500 py-4 text-center">
            No agent activity recorded yet. Run a workflow to view execution logs.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="text-slate-600 bg-slate-50 uppercase text-[10px] tracking-wider border-b border-slate-200">
                <tr>
                  <th className="py-2.5 px-3">Agent</th>
                  <th className="py-2.5 px-3">Task Executed</th>
                  <th className="py-2.5 px-3">Status</th>
                  <th className="py-2.5 px-3">Duration</th>
                  <th className="py-2.5 px-3">Timestamp</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {stats?.recent_agent_activity?.map((log) => (
                  <tr key={log.id} className="hover:bg-slate-50/80 transition-colors">
                    <td className="py-2.5 px-3 font-semibold text-slate-900">
                      {log.agent_name}
                    </td>
                    <td className="py-2.5 px-3 text-slate-700">{log.task}</td>
                    <td className="py-2.5 px-3">
                      <span className="px-2 py-0.5 rounded text-[10px] font-semibold uppercase bg-emerald-50 text-emerald-700 border border-emerald-200">
                        {log.status}
                      </span>
                    </td>
                    <td className="py-2.5 px-3 text-slate-600 font-mono">
                      {log.duration_seconds}s
                    </td>
                    <td className="py-2.5 px-3 text-slate-500 font-mono">
                      {log.timestamp ? log.timestamp.replace('T', ' ').substring(0, 19) : '-'}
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
