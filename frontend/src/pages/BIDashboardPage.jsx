import React, { useState, useEffect } from 'react';
import {
  BarChart3,
  TrendingUp,
  Download,
  FileSpreadsheet,
  FileText,
  ShieldCheck,
  Database,
  ArrowUpRight,
  Sparkles,
  Loader2,
  RefreshCw,
  Lightbulb,
  CheckCircle2,
  AlertTriangle,
  Layers,
  Bot,
  Send,
  X,
  Wrench,
  ChevronDown,
  ChevronUp
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from 'recharts';
import { agentApi, reportApi } from '../services/api';
import { useDataset } from '../context/DatasetContext';
import { useNavigate } from 'react-router-dom';

const PALETTE = ['#2563EB', '#059669', '#D97706', '#DC2626', '#7C3AED', '#DB2777', '#0D9488'];

export const BIDashboardPage = () => {
  const { selectedDatasetId, selectedDataset } = useDataset();
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(false);
  const [chatOpen, setChatOpen] = useState(false);
  const [chatQuery, setChatQuery] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const [autonomousMode, setAutonomousMode] = useState(false);
  const [expandedChatSteps, setExpandedChatSteps] = useState({});
  const [chatHistory, setChatHistory] = useState([
    {
      role: 'assistant',
      text: 'Hello! I am your AI Analytics Copilot powered by openai/gpt-oss-120b & 20b. Ask me anything, or toggle Autonomous Agent Mode to watch me iteratively reason and call Python tools to solve complex goals.'
    }
  ]);
  const navigate = useNavigate();

  const toggleChatStep = (msgIdx) => {
    setExpandedChatSteps((prev) => ({ ...prev, [msgIdx]: !prev[msgIdx] }));
  };

  const handleSendChat = async (e) => {
    e.preventDefault();
    if (!chatQuery.trim() || chatLoading || !selectedDatasetId) return;

    const userText = chatQuery.trim();
    setChatQuery('');
    setChatHistory((prev) => [...prev, { role: 'user', text: userText }]);
    setChatLoading(true);

    try {
      if (autonomousMode) {
        // Run Autonomous ReAct Agent Loop
        const res = await agentApi.runAutonomousAgent(selectedDatasetId, userText, 6);
        setChatHistory((prev) => [
          ...prev,
          {
            role: 'assistant',
            text: res.data.final_answer,
            model: res.data.engine,
            mode: res.data.engine?.includes('live_llm') ? 'live_llm' : 'deterministic_fallback',
            steps: res.data.steps,
            tools: res.data.tools_used,
            isAutonomous: true
          }
        ]);
      } else {
        // Standard conversational Q&A
        const res = await agentApi.chatWithDataset(selectedDatasetId, userText);
        setChatHistory((prev) => [
          ...prev,
          {
            role: 'assistant',
            text: res.data.answer,
            model: res.data.model,
            mode: res.data.mode
          }
        ]);
      }
    } catch (err) {
      setChatHistory((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: 'Error communicating with AI Copilot: ' + (err.response?.data?.detail || err.message)
        }
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  const fetchDashboard = async (refresh = false) => {
    if (!selectedDatasetId) return;
    try {
      setLoading(true);
      const res = refresh
        ? await agentApi.runDashboard(selectedDatasetId)
        : await agentApi.dashboard(selectedDatasetId);
      setDashboard(res.data);
    } catch (err) {
      console.error('Failed to load dashboard:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedDatasetId) {
      fetchDashboard();
    }
  }, [selectedDatasetId]);

  if (!selectedDatasetId) {
    return (
      <div className="py-16 text-center max-w-md mx-auto space-y-3">
        <BarChart3 className="w-12 h-12 text-slate-400 mx-auto" />
        <h3 className="text-base font-bold text-slate-900">No Dataset Selected</h3>
        <p className="text-xs text-slate-500">Please select or upload a dataset first.</p>
        <button
          onClick={() => navigate('/import')}
          className="text-xs font-semibold bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg shadow-xs"
        >
          Go to Data Import
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Title & Report Export Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 flex items-center">
            <BarChart3 className="w-5 h-5 mr-2.5 text-blue-600" />
            Executive BI Dashboard & Verified Insights
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Dynamic visualizations powered by Recharts and actionable recommendations with mathematical evidence.
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={() => setChatOpen(!chatOpen)}
            className={`flex items-center text-xs font-semibold px-3.5 py-2 rounded-lg border transition-all shadow-xs ${
              chatOpen
                ? 'bg-blue-600 text-white border-blue-600'
                : 'bg-white hover:bg-slate-50 text-slate-700 border-slate-300'
            }`}
          >
            <Bot className={`w-3.5 h-3.5 mr-1.5 ${chatOpen ? 'text-white' : 'text-blue-600'}`} />
            {chatOpen ? 'Close AI Copilot' : 'Ask AI Copilot'}
          </button>
          <button
            onClick={() => fetchDashboard(true)}
            disabled={loading}
            className="flex items-center text-xs font-medium bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 shadow-xs px-3 py-2 rounded-lg transition-all"
          >
            <RefreshCw className={`w-3.5 h-3.5 mr-1.5 ${loading ? 'animate-spin' : ''}`} />
            Refresh Charts
          </button>
          <a
            href={reportApi.pdfUrl(selectedDatasetId, 'complete')}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center text-xs font-semibold bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg shadow-xs transition-all"
          >
            <FileText className="w-3.5 h-3.5 mr-1.5" />
            Export Executive PDF
          </a>
        </div>
      </div>

      {loading && !dashboard ? (
        <div className="py-20 text-center">
          <Loader2 className="w-8 h-8 text-blue-600 animate-spin mx-auto mb-3" />
          <p className="text-sm font-semibold text-slate-800">
            Synthesizing Visualizations & Evidence-Grounded Insights...
          </p>
        </div>
      ) : dashboard ? (
        <>
          {/* Executive Intelligence Mission Briefing Banner */}
          {dashboard.executive_summary && (
            <div className="bg-gradient-to-r from-blue-50/70 via-indigo-50/50 to-white border border-blue-200/80 rounded-xl p-5 shadow-xs flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
              <div className="flex items-start space-x-3">
                <div className="w-9 h-9 rounded-lg bg-blue-600 text-white flex items-center justify-center shrink-0 mt-0.5">
                  <Sparkles className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                    Executive Intelligence Mission Briefing
                  </h3>
                  <p className="text-xs text-slate-700 mt-1 leading-relaxed">
                    {dashboard.executive_summary}
                  </p>
                </div>
              </div>
              <div className="shrink-0">
                {dashboard.generation_engine === 'live_llm' ? (
                  <span className="inline-flex items-center text-[10px] font-semibold px-2.5 py-1 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-300 font-mono shadow-2xs">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 mr-1.5 animate-pulse"></span>
                    Synthesized by AI (openai/gpt-oss)
                  </span>
                ) : (
                  <span className="inline-flex items-center text-[10px] font-semibold px-2.5 py-1 rounded-full bg-white text-slate-700 border border-slate-300 font-mono shadow-2xs">
                    Rule-Grounded Engine
                  </span>
                )}
              </div>
            </div>
          )}

          {/* Executive KPI Cards Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {dashboard.kpi_cards?.map((kpi) => (
              <div
                key={kpi.id}
                className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs space-y-2 flex flex-col justify-between"
              >
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                    {kpi.title}
                  </span>
                  <span className={`text-[10px] px-2 py-0.5 rounded font-semibold uppercase ${
                    kpi.badge_color === 'emerald'
                      ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                      : kpi.badge_color === 'blue'
                      ? 'bg-blue-50 text-blue-700 border border-blue-200'
                      : 'bg-indigo-50 text-indigo-700 border border-indigo-200'
                  }`}>
                    {kpi.badge}
                  </span>
                </div>
                <div>
                  <p className="text-2xl font-extrabold text-slate-900">{kpi.value}</p>
                  <p className="text-[11px] text-slate-500 mt-1">{kpi.subtitle}</p>
                </div>
              </div>
            ))}
          </div>

          {/* Interactive Recharts Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {dashboard.charts?.map((chart) => {
              if (chart.type === 'bar') {
                return (
                  <div
                    key={chart.id}
                    className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4"
                  >
                    <div>
                      <h3 className="text-sm font-bold text-slate-900">{chart.title}</h3>
                      <p className="text-xs text-slate-500 mt-0.5">{chart.description}</p>
                    </div>
                    <div className="h-72 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={chart.data} margin={{ top: 10, right: 10, left: -10, bottom: 20 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                          <XAxis dataKey={chart.x_axis_key} stroke="#64748b" fontSize={11} angle={-15} textAnchor="end" />
                          <YAxis stroke="#64748b" fontSize={11} />
                          <Tooltip
                            contentStyle={{ backgroundColor: '#ffffff', borderColor: '#cbd5e1', borderRadius: '8px', fontSize: '12px', color: '#0f172a', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                            itemStyle={{ color: '#0f172a' }}
                          />
                          <Bar dataKey={chart.y_axis_key} fill="#2563eb" radius={[4, 4, 0, 0]}>
                            {chart.data?.map((entry, index) => (
                              <Cell key={`cell-${index}`} fill={entry.fill || PALETTE[index % PALETTE.length]} />
                            ))}
                          </Bar>
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                );
              }

              if (chart.type === 'donut') {
                return (
                  <div
                    key={chart.id}
                    className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4"
                  >
                    <div>
                      <h3 className="text-sm font-bold text-slate-900">{chart.title}</h3>
                      <p className="text-xs text-slate-500 mt-0.5">{chart.description}</p>
                    </div>
                    <div className="h-72 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={chart.data}
                            dataKey={chart.data_key}
                            nameKey={chart.name_key}
                            cx="50%"
                            cy="50%"
                            innerRadius={60}
                            outerRadius={90}
                            paddingAngle={3}
                            label={({ name, share }) => `${name} (${share || ''}%)`}
                            labelLine={false}
                          >
                            {chart.data?.map((entry, index) => (
                              <Cell key={`donut-${index}`} fill={entry.fill || PALETTE[index % PALETTE.length]} />
                            ))}
                          </Pie>
                          <Tooltip
                            contentStyle={{ backgroundColor: '#ffffff', borderColor: '#cbd5e1', borderRadius: '8px', fontSize: '12px', color: '#0f172a', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                            itemStyle={{ color: '#0f172a' }}
                          />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                );
              }

              if (chart.type === 'line') {
                return (
                  <div
                    key={chart.id}
                    className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4 lg:col-span-2"
                  >
                    <div>
                      <h3 className="text-sm font-bold text-slate-900">{chart.title}</h3>
                      <p className="text-xs text-slate-500 mt-0.5">{chart.description}</p>
                    </div>
                    <div className="h-72 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={chart.data} margin={{ top: 10, right: 20, left: 0, bottom: 10 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                          <XAxis dataKey={chart.x_axis_key} stroke="#64748b" fontSize={11} />
                          <YAxis stroke="#64748b" fontSize={11} />
                          <Tooltip
                            contentStyle={{ backgroundColor: '#ffffff', borderColor: '#cbd5e1', borderRadius: '8px', fontSize: '12px', color: '#0f172a', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                            itemStyle={{ color: '#0f172a' }}
                          />
                          <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
                          {chart.series?.map((s) => (
                            <Line
                              key={s.key}
                              type="monotone"
                              dataKey={s.key}
                              name={s.name}
                              stroke={s.color}
                              strokeWidth={2.5}
                              dot={{ r: 3, fill: s.color }}
                            />
                          ))}
                        </LineChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                );
              }

              if (chart.type === 'histogram') {
                return (
                  <div
                    key={chart.id}
                    className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4"
                  >
                    <div>
                      <h3 className="text-sm font-bold text-slate-900">{chart.title}</h3>
                      <p className="text-xs text-slate-500 mt-0.5">{chart.description}</p>
                    </div>
                    <div className="h-72 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={chart.data} margin={{ top: 10, right: 10, left: -10, bottom: 20 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                          <XAxis dataKey={chart.x_axis_key} stroke="#64748b" fontSize={10} angle={-20} textAnchor="end" />
                          <YAxis stroke="#64748b" fontSize={11} />
                          <Tooltip
                            contentStyle={{ backgroundColor: '#ffffff', borderColor: '#cbd5e1', borderRadius: '8px', fontSize: '12px', color: '#0f172a', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                            itemStyle={{ color: '#0f172a' }}
                          />
                          <Bar dataKey={chart.y_axis_key} fill="#0284c7" radius={[4, 4, 0, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                );
              }

              return null;
            })}
          </div>

          {/* Evidence-Backed Business Insights */}
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
              <h3 className="text-base font-bold text-slate-900 flex items-center">
                <Lightbulb className="w-5 h-5 mr-2 text-amber-500" />
                Verified Strategic Business Recommendations
              </h3>
              <div className="flex items-center space-x-2">
                {dashboard.generation_engine === 'live_llm' ? (
                  <span className="inline-flex items-center text-[11px] font-semibold px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 mr-1.5 animate-pulse"></span>
                    Synthesized by AI (openai/gpt-oss-20b)
                  </span>
                ) : (
                  <span className="inline-flex items-center text-[11px] font-semibold px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 border border-slate-300">
                    <span className="w-1.5 h-1.5 rounded-full bg-slate-500 mr-1.5"></span>
                    Rule-Grounded Engine (Deterministic)
                  </span>
                )}
                <span className="text-xs text-slate-500 font-mono hidden md:inline">
                  • 100% Mathematically Anchored
                </span>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {dashboard.business_insights?.map((ins, idx) => (
                <div
                  key={ins.id || idx}
                  className="bg-slate-50 border border-slate-200 rounded-xl p-5 space-y-3 flex flex-col justify-between"
                >
                  <div className="space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-slate-900">
                        {ins.title}
                      </span>
                      <div className="flex items-center space-x-1.5">
                        <span className={`text-[10px] font-semibold px-2 py-0.5 rounded border ${
                          ins.source_engine === 'live_llm'
                            ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                            : 'bg-slate-100 text-slate-600 border-slate-200'
                        }`}>
                          {ins.source_engine === 'live_llm' ? '✨ AI Reasoning' : '⚡ Rule Engine'}
                        </span>
                        <span className="text-[10px] font-semibold uppercase px-2 py-0.5 rounded bg-blue-100 text-blue-700 border border-blue-200">
                          {ins.category}
                        </span>
                        <span className="text-[10px] font-semibold uppercase px-2 py-0.5 rounded bg-purple-100 text-purple-700 border border-purple-200">
                          {ins.impact_level} Impact
                        </span>
                      </div>
                    </div>

                    <p className="text-xs text-slate-700 font-medium leading-relaxed">
                      {ins.insight}
                    </p>

                    {/* Concrete Mathematical Evidence Box */}
                    <div className="bg-white border border-slate-300 p-2.5 rounded-lg text-[11px] text-slate-800 font-mono shadow-xs">
                      <span className="text-slate-500 font-semibold uppercase text-[9px] block mb-0.5">
                        Calculated Evidence Citation:
                      </span>
                      {ins.evidence}
                    </div>

                    <p className="text-xs text-slate-600 leading-relaxed">
                      <span className="text-slate-900 font-semibold">Strategic Meaning:</span> {ins.business_interpretation}
                    </p>
                  </div>

                  <div className="pt-3 border-t border-slate-200">
                    <span className="text-[10px] text-emerald-700 font-bold uppercase tracking-wider block mb-1">
                      Actionable Recommendation:
                    </span>
                    <p className="text-xs text-slate-800 font-medium">
                      {ins.actionable_recommendation}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </>
      ) : null}

      {/* Slide-Over Conversational AI Copilot Drawer */}
      {chatOpen && (
        <div className="fixed inset-y-0 right-0 w-full max-w-md bg-white border-l border-slate-200 shadow-2xl z-50 flex flex-col justify-between">
          {/* Header */}
          <div className="p-4 border-b border-slate-200 bg-slate-50 space-y-2.5">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <div className="w-8 h-8 rounded-lg bg-blue-100 flex items-center justify-center text-blue-700">
                  <Bot className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-slate-900">AI Analytics Copilot</h3>
                  <p className="text-[10px] text-slate-500 font-mono">
                    {autonomousMode ? 'Autonomous ReAct Agent Loop' : 'Interactive Conversational Q&A'}
                  </p>
                </div>
              </div>
              <button
                onClick={() => setChatOpen(false)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-200/60"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {/* Mode Switcher */}
            <div className="flex items-center space-x-1.5 bg-slate-200/70 p-1 rounded-lg">
              <button
                type="button"
                onClick={() => setAutonomousMode(false)}
                className={`flex-1 py-1 px-2 rounded-md text-[10px] font-bold transition-all ${
                  !autonomousMode ? 'bg-white text-blue-700 shadow-xs' : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                ⚡ Fast Q&A
              </button>
              <button
                type="button"
                onClick={() => setAutonomousMode(true)}
                className={`flex-1 py-1 px-2 rounded-md text-[10px] font-bold transition-all ${
                  autonomousMode ? 'bg-indigo-600 text-white shadow-xs' : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                🤖 Autonomous ReAct Loop
              </button>
            </div>
          </div>

          {/* Chat Messages */}
          <div className="p-4 flex-1 overflow-y-auto space-y-3 text-xs">
            {chatHistory.map((msg, i) => (
              <div
                key={i}
                className={`flex flex-col ${msg.role === 'user' ? 'items-end' : 'items-start'}`}
              >
                <div
                  className={`max-w-[88%] p-3 rounded-xl leading-relaxed whitespace-pre-wrap ${
                    msg.role === 'user'
                      ? 'bg-blue-600 text-white rounded-br-none shadow-xs'
                      : 'bg-slate-100 text-slate-800 border border-slate-200 rounded-bl-none'
                  }`}
                >
                  {msg.text}

                  {/* Expandable ReAct Tool Calling Trace */}
                  {msg.steps && msg.steps.length > 0 && (
                    <div className="mt-2.5 pt-2 border-t border-slate-200/80">
                      <button
                        type="button"
                        onClick={() => toggleChatStep(i)}
                        className="flex items-center text-indigo-700 hover:text-indigo-900 font-bold text-[10px]"
                      >
                        <Wrench className="w-3 h-3 mr-1" />
                        {msg.steps.length} Tool Iterations ({msg.tools?.join(', ')})
                        {expandedChatSteps[i] ? <ChevronUp className="w-3 h-3 ml-1" /> : <ChevronDown className="w-3 h-3 ml-1" />}
                      </button>

                      {expandedChatSteps[i] && (
                        <div className="mt-2 space-y-2 max-h-56 overflow-y-auto font-mono text-[10px]">
                          {msg.steps.map((st, sIdx) => (
                            <div key={sIdx} className="bg-white p-2 rounded-lg border border-slate-200 shadow-2xs space-y-1">
                              <span className="font-bold text-sky-700 block">
                                Step {st.step}: {st.tool_name}()
                              </span>
                              {st.thought && (
                                <p className="text-slate-600 font-sans italic text-[9px]">
                                  💭 {st.thought}
                                </p>
                              )}
                              <pre className="text-emerald-700 text-[9px] overflow-x-auto bg-slate-50 p-1.5 rounded max-h-24">
                                {JSON.stringify(st.observation, null, 1)}
                              </pre>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>

                {msg.mode && (
                  <div className="mt-1 flex items-center px-1">
                    {msg.mode === 'live_llm' ? (
                      <span className="inline-flex items-center text-[10px] font-medium text-emerald-700 bg-emerald-50 border border-emerald-200 rounded px-1.5 py-0.5 font-mono">
                        <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 mr-1 animate-pulse"></span>
                        {msg.isAutonomous ? 'Autonomous ReAct Agent' : 'Live AI (openai/gpt-oss)'}
                      </span>
                    ) : (
                      <span className="inline-flex items-center text-[10px] font-medium text-slate-600 bg-slate-100 border border-slate-300 rounded px-1.5 py-0.5 font-mono">
                        <span className="w-1.5 h-1.5 rounded-full bg-slate-400 mr-1"></span>
                        Rule-Grounded Engine
                      </span>
                    )}
                  </div>
                )}
              </div>
            ))}
            {chatLoading && (
              <div className="flex items-center text-slate-500 space-x-2 text-xs py-2">
                <Loader2 className="w-4 h-4 animate-spin text-blue-600" />
                <span>
                  {autonomousMode ? 'Autonomous Agent reasoning and executing tool loop...' : 'AI Copilot evaluating dataset...'}
                </span>
              </div>
            )}
          </div>

          {/* Query Input Box */}
          <form onSubmit={handleSendChat} className="p-3 border-t border-slate-200 bg-white">
            <div className="flex items-center space-x-2">
              <input
                type="text"
                placeholder="Ask about revenue, categories, anomalies..."
                value={chatQuery}
                onChange={(e) => setChatQuery(e.target.value)}
                className="flex-1 bg-slate-50 border border-slate-300 rounded-lg px-3 py-2 text-xs text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-1 focus:ring-blue-500"
              />
              <button
                type="submit"
                disabled={chatLoading || !chatQuery.trim()}
                className={`p-2 rounded-lg text-white transition-all ${
                  chatLoading || !chatQuery.trim()
                    ? 'bg-slate-300 cursor-not-allowed'
                    : 'bg-blue-600 hover:bg-blue-700 shadow-xs'
                }`}
              >
                <Send className="w-4 h-4" />
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
