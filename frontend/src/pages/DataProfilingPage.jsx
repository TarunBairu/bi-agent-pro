import React, { useState, useEffect } from 'react';
import {
  ScanSearch,
  ShieldCheck,
  AlertTriangle,
  Copy,
  Table,
  CheckCircle2,
  ArrowRight,
  Loader2,
  Sparkles,
  BarChart2,
  RefreshCw
} from 'lucide-react';
import { agentApi } from '../services/api';
import { useDataset } from '../context/DatasetContext';
import { useNavigate } from 'react-router-dom';

export const DataProfilingPage = () => {
  const { selectedDatasetId, selectedDataset } = useDataset();
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const fetchProfile = async (refresh = false) => {
    if (!selectedDatasetId) return;
    try {
      setLoading(true);
      setError(null);
      const res = refresh
        ? await agentApi.runProfiling(selectedDatasetId)
        : await agentApi.profile(selectedDatasetId);
      setProfile(res.data);
    } catch (err) {
      console.error('Failed to load profile:', err);
      setError(err.response?.data?.detail || 'Failed to profile dataset.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedDatasetId) {
      fetchProfile();
    }
  }, [selectedDatasetId]);

  if (!selectedDatasetId) {
    return (
      <div className="py-16 text-center max-w-md mx-auto space-y-3">
        <ScanSearch className="w-12 h-12 text-slate-400 mx-auto" />
        <h3 className="text-base font-bold text-slate-900">No Dataset Selected</h3>
        <p className="text-xs text-slate-500">
          Please upload or select a dataset on the Import page first.
        </p>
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
      {/* Title & Actions */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 flex items-center">
            <ScanSearch className="w-5 h-5 mr-2.5 text-blue-600" />
            Data Profiling Agent
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Deterministic data health assessment, IQR outlier bounds, correlation analysis, and data hygiene scoring.
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={() => fetchProfile(true)}
            disabled={loading}
            className="flex items-center text-xs font-medium bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 shadow-xs px-3 py-2 rounded-lg transition-all"
          >
            <RefreshCw className={`w-3.5 h-3.5 mr-1.5 ${loading ? 'animate-spin' : ''}`} />
            Re-Profile Dataset
          </button>

          <button
            onClick={() => navigate('/cleaning')}
            className="flex items-center text-xs font-semibold bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-all shadow-xs"
          >
            Proceed to Data Cleaning <ArrowRight className="w-3.5 h-3.5 ml-1.5" />
          </button>
        </div>
      </div>

      {loading && !profile ? (
        <div className="py-20 text-center">
          <Loader2 className="w-8 h-8 text-blue-600 animate-spin mx-auto mb-3" />
          <p className="text-sm font-semibold text-slate-800">
            Data Profiling Agent Computing Statistics...
          </p>
          <p className="text-xs text-slate-500 mt-1">
            Calculating IQR bounds, missingness matrices, and Pearson correlations via Pandas & NumPy.
          </p>
        </div>
      ) : error ? (
        <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-red-800 text-xs flex items-center">
          <AlertTriangle className="w-4 h-4 mr-2 shrink-0 text-red-600" />
          {error}
        </div>
      ) : profile ? (
        <>
          {/* Top Row: Hygiene Score & Overview Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
            {/* Hygiene Score Card */}
            <div className="bg-white border border-slate-200 rounded-xl p-5 flex flex-col justify-between shadow-xs">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                  Data Quality Rating
                </span>
                <div className="w-8 h-8 rounded-lg bg-emerald-50 flex items-center justify-center text-emerald-600">
                  <ShieldCheck className="w-4 h-4" />
                </div>
              </div>
              <div className="my-2">
                <div className="flex items-baseline space-x-2">
                  <span className="text-3xl font-extrabold text-slate-900">
                    {profile.quality_score}
                  </span>
                  <span className="text-xs text-slate-500">/ 100</span>
                </div>
                <div className="w-full bg-slate-100 h-2 rounded-full mt-2 overflow-hidden">
                  <div
                    className={`h-full rounded-full ${
                      profile.quality_score >= 85
                        ? 'bg-emerald-500'
                        : profile.quality_score >= 70
                        ? 'bg-amber-500'
                        : 'bg-red-500'
                    }`}
                    style={{ width: `${profile.quality_score}%` }}
                  ></div>
                </div>
              </div>
              <p className="text-[11px] text-slate-500">
                {profile.quality_score >= 85
                  ? 'Excellent hygiene. Minimal remediation required.'
                  : profile.quality_score >= 70
                  ? 'Moderate defects detected. Cleaning recommended.'
                  : 'Significant nulls/outliers detected.'}
              </p>
            </div>

            {/* Total Cells & Memory */}
            <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Volume & Memory
              </span>
              <p className="text-xl font-bold text-slate-900 mt-2">
                {profile.overview.total_rows?.toLocaleString()} rows × {profile.overview.total_columns} cols
              </p>
              <p className="text-xs text-slate-500 mt-1">
                {profile.overview.total_cells?.toLocaleString()} data cells
              </p>
              <p className="text-[11px] text-slate-400 mt-2 font-mono">
                Memory: {profile.overview.memory_usage_mb} MB
              </p>
            </div>

            {/* Missing Data */}
            <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Missing Values
              </span>
              <p className="text-xl font-bold text-slate-900 mt-2">
                {profile.overview.total_missing_cells} cells
              </p>
              <p className="text-xs text-slate-500 mt-1">
                {profile.overview.missing_cells_percentage}% of entire dataset
              </p>
              <span className={`inline-block mt-2 px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${
                profile.overview.total_missing_cells === 0
                  ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                  : 'bg-amber-50 text-amber-700 border border-amber-200'
              }`}>
                {profile.overview.total_missing_cells === 0 ? 'Zero Nulls' : 'Imputation Needed'}
              </span>
            </div>

            {/* Distinct & Unique Cardinality Breakdown */}
            <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Distinct & Unique Cardinality
              </span>
              <p className="text-xl font-bold text-slate-900 mt-2">
                {Object.values(profile.columns_profile).reduce((acc, c) => acc + (c.distinct_count || 0), 0).toLocaleString()} Distinct Values
              </p>
              <p className="text-xs text-slate-500 mt-1">
                {Object.values(profile.columns_profile).reduce((acc, c) => acc + (c.unique_count || 0), 0).toLocaleString()} truly unique (occur once)
              </p>
              <span className="inline-block mt-2 px-2 py-0.5 rounded text-[10px] font-semibold uppercase bg-blue-50 text-blue-700 border border-blue-200">
                Discrete Entities Profiled
              </span>
            </div>

            {/* Duplicates */}
            <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Duplicate Rows
              </span>
              <p className="text-xl font-bold text-slate-900 mt-2">
                {profile.duplicates.duplicate_rows_count} rows
              </p>
              <p className="text-xs text-slate-500 mt-1">
                {profile.duplicates.duplicate_percentage}% duplication rate
              </p>
              <span className={`inline-block mt-2 px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${
                profile.duplicates.duplicate_rows_count === 0
                  ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                  : 'bg-red-50 text-red-700 border border-red-200'
              }`}>
                {profile.duplicates.duplicate_rows_count === 0 ? 'Unique Rows' : 'Deduplication Needed'}
              </span>
            </div>
          </div>

          {/* AI Narrative & Cleaning Recommendations */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 bg-white border border-slate-200 rounded-xl p-6 shadow-xs">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-sm font-bold text-slate-900 flex items-center">
                  <Sparkles className="w-4 h-4 mr-2 text-indigo-600" />
                  Executive Data Quality Interpretation
                </h3>
                {profile.generation_engine === 'live_llm' ? (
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
                {profile.ai_insights_summary}
              </div>
            </div>

            <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs">
              <h3 className="text-sm font-bold text-slate-900 mb-3 flex items-center">
                <CheckCircle2 className="w-4 h-4 mr-2 text-emerald-600" />
                Recommended Cleaning Operations
              </h3>
              <ul className="space-y-2">
                {profile.recommended_cleaning?.map((rec, idx) => (
                  <li
                    key={idx}
                    className="text-xs text-slate-700 bg-slate-50/80 border border-slate-200 p-2.5 rounded-lg flex items-start"
                  >
                    <span className="w-4 h-4 rounded-full bg-blue-100 text-blue-700 font-bold text-[10px] flex items-center justify-center shrink-0 mr-2 mt-0.5">
                      {idx + 1}
                    </span>
                    <span>{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* Complete Column-Level Cardinality & Data Types Matrix */}
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
              <div>
                <h3 className="text-sm font-bold text-slate-900 flex items-center">
                  <Table className="w-4 h-4 mr-2 text-indigo-600" />
                  Column-Level Distinct & Unique Cardinality Breakdown
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Distinguishes between <strong>Distinct</strong> (total non-identical categories / values) and <strong>Unique</strong> (values appearing exactly once without recurrence).
                </p>
              </div>
            </div>

            <div className="overflow-x-auto border border-slate-200 rounded-lg">
              <table className="w-full text-left text-xs whitespace-nowrap">
                <thead className="bg-slate-50 text-slate-700 border-b border-slate-200 uppercase text-[10px]">
                  <tr>
                    <th className="py-2.5 px-3">Column Name</th>
                    <th className="py-2.5 px-3">Inferred Type</th>
                    <th className="py-2.5 px-3">Data Type</th>
                    <th className="py-2.5 px-3">Distinct Values</th>
                    <th className="py-2.5 px-3">Distinct %</th>
                    <th className="py-2.5 px-3">Unique (Occur Once)</th>
                    <th className="py-2.5 px-3">Unique %</th>
                    <th className="py-2.5 px-3">Missing Records</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 font-mono">
                  {Object.entries(profile.columns_profile).map(([colName, col]) => (
                    <tr key={colName} className="hover:bg-slate-50/80 transition-colors">
                      <td className="py-2 px-3 font-semibold text-slate-900 font-sans">
                        {colName}
                      </td>
                      <td className="py-2 px-3">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${
                          col.inferred_type === 'numerical'
                            ? 'bg-blue-50 text-blue-700 border border-blue-200'
                            : col.inferred_type === 'datetime'
                            ? 'bg-purple-50 text-purple-700 border border-purple-200'
                            : 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                        }`}>
                          {col.inferred_type}
                        </span>
                      </td>
                      <td className="py-2 px-3 text-slate-500 text-[11px]">{col.pandas_dtype}</td>
                      <td className="py-2 px-3 font-semibold text-slate-900">
                        {col.distinct_count ?? col.unique_count}
                      </td>
                      <td className="py-2 px-3 text-slate-600">
                        {col.distinct_percentage ?? col.unique_percentage}%
                      </td>
                      <td className="py-2 px-3 font-semibold text-indigo-700">
                        {col.unique_count ?? 0}
                      </td>
                      <td className="py-2 px-3 text-indigo-600">
                        {col.unique_percentage ?? 0}%
                      </td>
                      <td className="py-2 px-3 text-slate-600">
                        {col.missing_count} ({col.missing_percentage}%)
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Numerical Features Statistics Table */}
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4">
            <h3 className="text-sm font-bold text-slate-900 flex items-center">
              <BarChart2 className="w-4 h-4 mr-2 text-blue-600" />
              Numerical Features: Descriptive Statistics & IQR Outliers
            </h3>

            <div className="overflow-x-auto border border-slate-200 rounded-lg">
              <table className="w-full text-left text-xs whitespace-nowrap">
                <thead className="bg-slate-50 text-slate-700 border-b border-slate-200 uppercase text-[10px]">
                  <tr>
                    <th className="py-2.5 px-3">Column</th>
                    <th className="py-2.5 px-3">Missing</th>
                    <th className="py-2.5 px-3">Mean</th>
                    <th className="py-2.5 px-3">Median</th>
                    <th className="py-2.5 px-3">Std Dev</th>
                    <th className="py-2.5 px-3">Min</th>
                    <th className="py-2.5 px-3">Max</th>
                    <th className="py-2.5 px-3">Q1</th>
                    <th className="py-2.5 px-3">Q3</th>
                    <th className="py-2.5 px-3">IQR Outliers</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 font-mono">
                  {Object.entries(profile.columns_profile)
                    .filter(([_, col]) => col.inferred_type === 'numerical' && col.numerical_stats)
                    .map(([colName, col]) => {
                      const stats = col.numerical_stats;
                      const outliers = col.outliers;
                      return (
                        <tr key={colName} className="hover:bg-slate-50/80 transition-colors">
                          <td className="py-2 px-3 font-semibold text-slate-900">
                            {colName}
                          </td>
                          <td className="py-2 px-3 text-slate-600">
                            {col.missing_count} ({col.missing_percentage}%)
                          </td>
                          <td className="py-2 px-3 text-slate-700">{stats.mean}</td>
                          <td className="py-2 px-3 text-slate-700">{stats.median}</td>
                          <td className="py-2 px-3 text-slate-600">{stats.std}</td>
                          <td className="py-2 px-3 text-slate-700">{stats.min}</td>
                          <td className="py-2 px-3 text-slate-700">{stats.max}</td>
                          <td className="py-2 px-3 text-slate-600">{stats.q1}</td>
                          <td className="py-2 px-3 text-slate-600">{stats.q3}</td>
                          <td className="py-2 px-3">
                            {outliers?.outlier_count > 0 ? (
                              <span className="text-amber-700 font-semibold bg-amber-50 border border-amber-200 px-2 py-0.5 rounded text-[11px]">
                                {outliers.outlier_count} ({outliers.outlier_percentage}%)
                              </span>
                            ) : (
                              <span className="text-slate-400">0</span>
                            )}
                          </td>
                        </tr>
                      );
                    })}
                </tbody>
              </table>
            </div>
          </div>

          {/* Categorical Features Breakdown */}
          <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4">
            <h3 className="text-sm font-bold text-slate-900 flex items-center">
              <Table className="w-4 h-4 mr-2 text-emerald-600" />
              Categorical Features: Frequency & Cardinality
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {Object.entries(profile.columns_profile)
                .filter(([_, col]) => col.inferred_type === 'categorical' && col.categorical_stats)
                .map(([colName, col]) => {
                  const catStats = col.categorical_stats;
                  return (
                    <div
                      key={colName}
                      className="bg-slate-50 border border-slate-200 rounded-lg p-4 space-y-2"
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-slate-900">{colName}</span>
                        <div className="flex items-center space-x-1.5 font-mono text-[10px]">
                          <span className="text-blue-700 bg-blue-50 border border-blue-200 px-1.5 py-0.5 rounded">
                            {col.distinct_count ?? catStats.distinct_count ?? catStats.unique_count} distinct
                          </span>
                          <span className="text-indigo-700 bg-indigo-50 border border-indigo-200 px-1.5 py-0.5 rounded">
                            {col.unique_count ?? catStats.unique_count ?? 0} unique
                          </span>
                        </div>
                      </div>
                      <p className="text-[11px] text-slate-600">
                        Top Category: <span className="text-slate-900 font-semibold">{catStats.most_frequent}</span> ({catStats.most_frequent_frequency} records)
                      </p>
                      <div className="pt-2 border-t border-slate-200 space-y-1">
                        {Object.entries(catStats.category_percentages || {}).slice(0, 4).map(([cat, pct]) => (
                          <div key={cat} className="flex justify-between text-[10px] text-slate-600 font-mono">
                            <span className="truncate pr-2">{cat}</span>
                            <span>{pct}%</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  );
                })}
            </div>
          </div>

          {/* Correlation Grid Highlights */}
          {profile.correlations?.strong_correlations?.length > 0 && (
            <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs">
              <h3 className="text-sm font-bold text-slate-900 mb-3">
                Identified Correlation Pairs (|r| ≥ 0.5)
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
                {profile.correlations.strong_correlations.map((pair, idx) => (
                  <div
                    key={idx}
                    className="p-3 rounded-lg bg-slate-50 border border-slate-200 flex items-center justify-between"
                  >
                    <div>
                      <span className="text-xs text-slate-800 font-semibold">
                        {pair.col1} ↔ {pair.col2}
                      </span>
                      <p className="text-[10px] text-slate-500 capitalize">
                        {pair.strength} {pair.direction}
                      </p>
                    </div>
                    <span className="text-xs font-mono font-bold text-blue-600">
                      {pair.correlation.toFixed(2)}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      ) : null}
    </div>
  );
};
