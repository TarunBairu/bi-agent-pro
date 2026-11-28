import React, { useState, useEffect } from 'react';
import {
  TrendingUp,
  BarChart3,
  AlertOctagon,
  LineChart,
  Loader2,
  Sparkles,
  ArrowRight,
  Calculator,
  RefreshCw
} from 'lucide-react';
import { agentApi } from '../services/api';
import { useDataset } from '../context/DatasetContext';
import { useNavigate } from 'react-router-dom';

export const DataAnalysisPage = () => {
  const { selectedDatasetId } = useDataset();
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [targetMetric, setTargetMetric] = useState('');
  const [dimension, setDimension] = useState('');
  const navigate = useNavigate();

  const fetchAnalysis = async (refresh = false) => {
    if (!selectedDatasetId) return;
    try {
      setLoading(true);
      const res = refresh
        ? await agentApi.runAnalysis(selectedDatasetId, {
            target_metric: targetMetric || null,
            dimension: dimension || null
          })
        : await agentApi.analysis(selectedDatasetId);
      setAnalysis(res.data);
    } catch (err) {
      console.error('Failed to load analysis:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedDatasetId) {
      fetchAnalysis();
    }
  }, [selectedDatasetId]);

  if (!selectedDatasetId) {
    return (
      <div className="py-16 text-center max-w-md mx-auto space-y-3">
        <TrendingUp className="w-12 h-12 text-slate-400 mx-auto" />
        <h3 className="text-base font-bold text-slate-900">No Dataset Selected</h3>
        <p className="text-xs text-slate-500">Please select a dataset to analyze.</p>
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
      {/* Title & Navigation */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 flex items-center">
            <TrendingUp className="w-5 h-5 mr-2.5 text-blue-600" />
            Data Analysis Agent
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Statistical KPIs, multi-dimensional breakdowns, IsolationForest anomalies, and Scikit-learn predictive modeling.
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={() => fetchAnalysis(true)}
            disabled={loading}
            className="flex items-center text-xs font-medium bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 shadow-xs px-3 py-2 rounded-lg transition-all"
          >
            <RefreshCw className={`w-3.5 h-3.5 mr-1.5 ${loading ? 'animate-spin' : ''}`} />
            Re-Calculate Analysis
          </button>
          <button
            onClick={() => navigate('/dashboard')}
            className="flex items-center text-xs font-semibold bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-all shadow-xs"
          >
            View BI Dashboard <ArrowRight className="w-3.5 h-3.5 ml-1.5" />
          </button>
        </div>
      </div>

      {loading && !analysis ? (
        <div className="py-20 text-center">
          <Loader2 className="w-8 h-8 text-blue-600 animate-spin mx-auto mb-3" />
          <p className="text-sm font-semibold text-slate-800">
            Data Analysis Agent Running Computation...
          </p>
          <p className="text-xs text-slate-500 mt-1">
            Executing Scikit-learn IsolationForest, linear regression, and aggregations.
          </p>
        </div>
      ) : analysis ? (
        <>
          {/* Executive Analytics Narrative */}
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-bold text-slate-900 flex items-center">
                <Sparkles className="w-4 h-4 mr-2 text-indigo-600" />
                Executive Analytics Synthesis & Statistical Diagnostic
              </h3>
              {analysis.generation_engine === 'live_llm' ? (
                <span className="inline-flex items-center text-[10px] font-semibold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-mono">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 mr-1 animate-pulse"></span>
                  Synthesized by AI (openai/gpt-oss)
                </span>
              ) : (
                <span className="inline-flex items-center text-[10px] font-semibold px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 border border-slate-300 font-mono">
                  Rule-Grounded Analysis
                </span>
              )}
            </div>
            <div className="text-xs text-slate-700 leading-relaxed whitespace-pre-line bg-slate-50 border border-slate-200 p-4 rounded-lg">
              {analysis.ai_analysis_narrative}
            </div>
          </div>

          {/* Key Performance Indicators (KPIs) */}
          <div className="space-y-3">
            <h3 className="text-sm font-bold text-slate-900 flex items-center">
              <Calculator className="w-4 h-4 mr-2 text-blue-600" />
              Calculated Key Performance Indicators
            </h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {analysis.kpis?.map((kpi) => (
                <div
                  key={kpi.metric_name}
                  className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs space-y-2"
                >
                  <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                    {kpi.metric_name}
                  </span>
                  <p className="text-2xl font-bold text-slate-900">
                    {kpi.total.toLocaleString()}
                  </p>
                  <div className="pt-2 border-t border-slate-100 text-[11px] text-slate-500 flex justify-between font-mono">
                    <span>Avg: {kpi.average.toLocaleString()}</span>
                    <span>Max: {kpi.max.toLocaleString()}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Group Breakdown & Trend Analysis Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Primary Group Breakdown */}
            {analysis.primary_dimension_breakdown && (
              <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-bold text-slate-900 flex items-center">
                    <BarChart3 className="w-4 h-4 mr-2 text-emerald-600" />
                    {analysis.primary_dimension_breakdown.metric} by {analysis.primary_dimension_breakdown.dimension}
                  </h3>
                  <span className="text-xs bg-emerald-50 text-emerald-700 border border-emerald-200 px-2 py-0.5 rounded font-semibold">
                    Top: {analysis.primary_dimension_breakdown.top_performer} ({analysis.primary_dimension_breakdown.top_performer_share}%)
                  </span>
                </div>

                <div className="overflow-x-auto border border-slate-200 rounded-lg">
                  <table className="w-full text-left text-xs whitespace-nowrap">
                    <thead className="bg-slate-50 text-slate-700 border-b border-slate-200 uppercase text-[10px]">
                      <tr>
                        <th className="py-2.5 px-3 font-semibold">Category</th>
                        <th className="py-2.5 px-3 font-semibold">Total</th>
                        <th className="py-2.5 px-3 font-semibold">Mean</th>
                        <th className="py-2.5 px-3 font-semibold">Count</th>
                        <th className="py-2.5 px-3 font-semibold">Share</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 font-mono">
                      {analysis.primary_dimension_breakdown.groups?.map((g) => (
                        <tr key={g.category} className="hover:bg-slate-50/80 transition-colors">
                          <td className="py-2 px-3 font-semibold text-slate-900">{g.category}</td>
                          <td className="py-2 px-3 text-slate-700">{g.total.toLocaleString()}</td>
                          <td className="py-2 px-3 text-slate-600">{g.mean.toLocaleString()}</td>
                          <td className="py-2 px-3 text-slate-600">{g.count}</td>
                          <td className="py-2 px-3 font-semibold text-emerald-600">{g.percentage_share}%</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* Longitudinal Trend Summary */}
            {analysis.trend_analysis && (
              <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-bold text-slate-900 flex items-center">
                    <LineChart className="w-4 h-4 mr-2 text-cyan-600" />
                    Longitudinal Trajectory
                  </h3>
                  {analysis.trend_analysis.has_trend && (
                    <span className={`text-xs px-2 py-0.5 rounded font-semibold border ${
                      analysis.trend_analysis.growth_rate_percentage >= 0
                        ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                        : 'bg-red-50 text-red-700 border-red-200'
                    }`}>
                      Growth: {analysis.trend_analysis.growth_rate_percentage > 0 ? '+' : ''}{analysis.trend_analysis.growth_rate_percentage}%
                    </span>
                  )}
                </div>

                {analysis.trend_analysis.has_trend ? (
                  <div className="space-y-3">
                    <p className="text-xs text-slate-500">
                      Aggregated by <span className="text-slate-800 font-semibold">{analysis.trend_analysis.periodicity}</span> timeline over <span className="text-slate-800 font-semibold">{analysis.trend_analysis.date_column}</span>.
                    </p>
                    <div className="overflow-x-auto border border-slate-200 rounded-lg">
                      <table className="w-full text-left text-xs whitespace-nowrap">
                        <thead className="bg-slate-50 text-slate-700 border-b border-slate-200 uppercase text-[10px]">
                          <tr>
                            <th className="py-2.5 px-3">Period</th>
                            <th className="py-2.5 px-3">{analysis.trend_analysis.primary_metric} Total</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100 font-mono">
                          {analysis.trend_analysis.timeline?.slice(0, 8).map((t) => (
                            <tr key={t.period} className="hover:bg-slate-50/80 transition-colors">
                              <td className="py-2 px-3 text-slate-900 font-semibold">{t.period}</td>
                              <td className="py-2 px-3 text-cyan-700 font-semibold">{t[analysis.trend_analysis.primary_metric]?.toLocaleString()}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                ) : (
                  <p className="text-xs text-slate-500 py-6 text-center">
                    No date columns detected for time series analysis.
                  </p>
                )}
              </div>
            )}
          </div>

          {/* Anomaly Detection & Predictive Model Row */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Scikit-learn IsolationForest */}
            {analysis.anomaly_detection && (
              <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-3">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-bold text-slate-900 flex items-center">
                    <AlertOctagon className="w-4 h-4 mr-2 text-amber-600" />
                    Anomaly Detection (IsolationForest)
                  </h3>
                  <span className="text-xs bg-amber-50 text-amber-800 border border-amber-200 px-2 py-0.5 rounded font-semibold">
                    {analysis.anomaly_detection.total_anomalies} Anomalies ({analysis.anomaly_detection.anomaly_percentage}%)
                  </span>
                </div>
                <p className="text-xs text-slate-600 leading-relaxed">
                  Scikit-learn IsolationForest evaluated standardized multi-feature distributions (contamination = 2%). Flagged records show extreme behavioral variance.
                </p>

                {analysis.anomaly_detection.anomalous_samples?.length > 0 && (
                  <div className="overflow-x-auto border border-slate-200 rounded-lg">
                    <table className="w-full text-left text-[11px] whitespace-nowrap">
                      <thead className="bg-slate-50 text-slate-700 border-b border-slate-200 uppercase text-[9px]">
                        <tr>
                          {Object.keys(analysis.anomaly_detection.anomalous_samples[0]).map((k) => (
                            <th key={k} className="py-1.5 px-2">{k}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100 font-mono">
                        {analysis.anomaly_detection.anomalous_samples.slice(0, 4).map((row, idx) => (
                          <tr key={idx} className="hover:bg-amber-50/50 text-amber-900">
                            {Object.values(row).map((val, i) => (
                              <td key={i} className="py-1.5 px-2">{String(val)}</td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            )}

            {/* Scikit-learn Linear Regression */}
            {analysis.predictive_model && analysis.predictive_model.valid_model && (
              <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-3">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-bold text-slate-900 flex items-center">
                    <TrendingUp className="w-4 h-4 mr-2 text-purple-600" />
                    Predictive Linear Regression
                  </h3>
                  <span className="text-xs bg-purple-50 text-purple-800 border border-purple-200 px-2 py-0.5 rounded font-mono font-semibold">
                    R² = {analysis.predictive_model.r2_score}
                  </span>
                </div>
                <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg text-xs space-y-1">
                  <p className="text-slate-800 font-semibold">
                    {analysis.predictive_model.relationship_summary}
                  </p>
                  <p className="text-slate-500 font-mono text-[11px]">
                    Slope: {analysis.predictive_model.slope} | Intercept: {analysis.predictive_model.intercept}
                  </p>
                </div>
              </div>
            )}
          </div>
        </>
      ) : null}
    </div>
  );
};
