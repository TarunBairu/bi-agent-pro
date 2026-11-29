import React from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import {
  LayoutDashboard,
  UploadCloud,
  ScanSearch,
  Sparkles,
  TrendingUp,
  BarChart3,
  Cpu,
  FileText,
  Play,
  Loader2,
  Database
} from 'lucide-react';
import { useDataset } from '../context/DatasetContext';
import mgmLogo from '../assets/mgm-logo.png';

const navigationItems = [
  { name: 'Overview', path: '/', icon: LayoutDashboard },
  { name: 'Data Import', path: '/import', icon: UploadCloud },
  { name: 'Data Profiling', path: '/profiling', icon: ScanSearch },
  { name: 'Data Cleaning', path: '/cleaning', icon: Sparkles },
  { name: 'Data Analysis', path: '/analysis', icon: TrendingUp },
  { name: 'BI Dashboard', path: '/dashboard', icon: BarChart3 },
  { name: 'Agent Monitor', path: '/agents', icon: Cpu },
  { name: 'Report Center', path: '/reports', icon: FileText },
];

export const DashboardLayout = () => {
  const {
    datasets,
    selectedDatasetId,
    selectedDataset,
    selectDataset,
    triggerFullWorkflow,
    isWorkflowRunning,
    activeWorkflow
  } = useDataset();

  const handleRunWorkflow = async () => {
    try {
      await triggerFullWorkflow('auto');
    } catch (err) {
      alert('Workflow execution error: ' + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div className="flex h-screen bg-[#f8fafc] text-slate-800 overflow-hidden font-sans">
      {/* Sidebar */}
      <aside className="w-64 bg-white border-r border-slate-200 flex flex-col justify-between shrink-0 shadow-xs">
        <div>
          {/* Top-Left Corner: MGM Logo & Platform Brand */}
          <div className="p-4 px-5 border-b border-slate-200 flex items-center space-x-3.5 bg-slate-50/60">
            <img
              src={mgmLogo}
              alt="MGM - MygoMinds Logo"
              className="w-13 h-13 object-contain rounded-full shadow-md border-2 border-white ring-1 ring-slate-200/80 hover:scale-105 transition-transform shrink-0"
              title="MGM - MygoMinds (Train Your Brain)"
            />
            <div className="min-w-0">
              <h1 className="font-extrabold text-base tracking-tight text-slate-900 leading-snug">
                BI-AGENT PRO
              </h1>
              <p className="text-[10px] text-blue-600 tracking-wider font-bold uppercase">
                MygoMinds Analytics
              </p>
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="p-3 space-y-1">
            {navigationItems.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end={item.path === '/'}
                  className={({ isActive }) =>
                    `flex items-center px-3.5 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                      isActive
                        ? 'bg-blue-50 text-blue-700 font-semibold border border-blue-200/80 shadow-xs'
                        : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                    }`
                  }
                >
                  <Icon className="w-4 h-4 mr-3 shrink-0" />
                  {item.name}
                </NavLink>
              );
            })}
          </nav>
        </div>

        {/* Sidebar Footer: System Status */}
        <div className="p-4 border-t border-slate-200 bg-slate-50/70">
          <div className="flex items-center justify-between text-xs mb-1.5">
            <span className="text-slate-600 font-medium">Multi-Agent Swarm</span>
            <span className="flex items-center text-emerald-700 font-semibold bg-emerald-100 px-2 py-0.5 rounded-full text-[11px]">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-600 mr-1.5 animate-pulse"></span>
              6 Online
            </span>
          </div>
          <p className="text-[11px] text-slate-500">
            Pandas • Scikit-learn • Groq • Recharts
          </p>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Top Header */}
        <header className="h-16 bg-white border-b border-slate-200 px-6 flex items-center justify-between z-10 shrink-0 shadow-xs">
          {/* Active Dataset Selector */}
          <div className="flex items-center space-x-3">
            <Database className="w-4 h-4 text-slate-500" />
            <span className="text-xs text-slate-500 uppercase tracking-wider font-semibold">
              Active Dataset:
            </span>
            <select
              value={selectedDatasetId || ''}
              onChange={(e) => selectDataset(e.target.value)}
              className="bg-white border border-slate-300 text-slate-800 text-xs rounded-lg px-3 py-1.5 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 max-w-xs shadow-xs"
            >
              {datasets.length === 0 && <option value="">No datasets uploaded</option>}
              {datasets.map((d) => (
                <option key={d.dataset_id} value={d.dataset_id}>
                  {d.filename} ({d.rows} rows, {d.columns} cols)
                </option>
              ))}
            </select>

            {selectedDataset && selectedDataset.processed_path && (
              <span className="text-[11px] bg-emerald-50 text-emerald-700 border border-emerald-200 px-2.5 py-0.5 rounded-full font-medium">
                Cleaned & Ready
              </span>
            )}
          </div>

          {/* Action Header Items */}
          <div className="flex items-center space-x-4">
            {/* Live Agent Status */}
            {activeWorkflow && (
              <div className="text-xs flex items-center text-slate-700 bg-slate-100 border border-slate-200 px-3 py-1.5 rounded-lg">
                <span className="text-slate-500 mr-1.5">Workflow:</span>
                <span className={`font-semibold capitalize ${
                  activeWorkflow.workflow_status === 'completed'
                    ? 'text-emerald-600'
                    : activeWorkflow.workflow_status === 'failed'
                    ? 'text-red-600'
                    : 'text-amber-600'
                }`}>
                  {activeWorkflow.workflow_status}
                </span>
                {activeWorkflow.current_agent && (
                  <span className="text-slate-500 ml-2">({activeWorkflow.current_agent})</span>
                )}
              </div>
            )}

            {/* Run Full Workflow Button */}
            <button
              onClick={handleRunWorkflow}
              disabled={isWorkflowRunning || !selectedDatasetId}
              className={`flex items-center text-xs font-semibold px-4 py-2 rounded-lg transition-all shadow-sm ${
                isWorkflowRunning
                  ? 'bg-blue-400 text-white cursor-not-allowed'
                  : !selectedDatasetId
                  ? 'bg-slate-200 text-slate-400 cursor-not-allowed'
                  : 'bg-blue-600 hover:bg-blue-700 text-white shadow-blue-500/20'
              }`}
            >
              {isWorkflowRunning ? (
                <>
                  <Loader2 className="w-3.5 h-3.5 mr-2 animate-spin text-white" />
                  Orchestrator Coordinating...
                </>
              ) : (
                <>
                  <Play className="w-3.5 h-3.5 mr-1.5 fill-current" />
                  Run Full AI Workflow
                </>
              )}
            </button>
          </div>
        </header>

        {/* Viewport Outlet */}
        <main className="flex-1 overflow-y-auto p-6 bg-[#f8fafc]">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
