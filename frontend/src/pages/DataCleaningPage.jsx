import React, { useState, useEffect } from 'react';
import {
  Sparkles,
  Download,
  CheckCircle2,
  AlertCircle,
  Table,
  Loader2,
  ArrowRight,
  Filter,
  Layers,
  FileSpreadsheet
} from 'lucide-react';
import { agentApi, datasetApi } from '../services/api';
import { useDataset } from '../context/DatasetContext';
import { useNavigate } from 'react-router-dom';

export const DataCleaningPage = () => {
  const { selectedDatasetId, selectedDataset, refreshDatasets } = useDataset();
  const [cleaningReport, setCleaningReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [cleaningMode, setCleaningMode] = useState('auto');
  const [previewCleaned, setPreviewCleaned] = useState(null);
  const [manualOperation, setManualOperation] = useState({
    operation_type: 'remove_duplicates',
    column: '',
    strategy: 'median',
    value: ''
  });
  const [message, setMessage] = useState(null);
  const navigate = useNavigate();

  const fetchCleaningReport = async () => {
    if (!selectedDatasetId) return;
    try {
      setLoading(true);
      const res = await agentApi.cleaningReport(selectedDatasetId);
      setCleaningReport(res.data);
      // Load cleaned preview
      const prev = await datasetApi.preview(selectedDatasetId, 10, true);
      setPreviewCleaned(prev.data);
    } catch (err) {
      console.error('Failed to load cleaning report:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedDatasetId) {
      fetchCleaningReport();
    }
  }, [selectedDatasetId]);

  const handleExecuteCleaning = async () => {
    if (!selectedDatasetId) return;
    try {
      setLoading(true);
      setMessage(null);
      const payload = {
        mode: cleaningMode,
        manual_operations: cleaningMode === 'manual' ? [manualOperation] : null
      };
      const res = await agentApi.runCleaning(selectedDatasetId, payload);
      setCleaningReport(res.data);
      setMessage({ type: 'success', text: res.data.message });
      await refreshDatasets(selectedDatasetId);
      const prev = await datasetApi.preview(selectedDatasetId, 10, true);
      setPreviewCleaned(prev.data);
    } catch (err) {
      setMessage({
        type: 'error',
        text: err.response?.data?.detail || 'Cleaning execution failed.'
      });
    } finally {
      setLoading(false);
    }
  };

  if (!selectedDatasetId) {
    return (
      <div className="py-16 text-center max-w-md mx-auto space-y-3">
        <Sparkles className="w-12 h-12 text-slate-400 mx-auto" />
        <h3 className="text-base font-bold text-slate-900">No Dataset Selected</h3>
        <p className="text-xs text-slate-500">Please select a dataset to clean.</p>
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
            <Sparkles className="w-5 h-5 mr-2.5 text-blue-600" />
            Data Cleaning Agent
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Transform raw datasets into analysis-ready assets with immutable source protection and full audit logs.
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <a
            href={agentApi.downloadCleanedUrl(selectedDatasetId, 'csv')}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center text-xs font-medium bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 shadow-xs px-3 py-2 rounded-lg transition-all"
          >
            <Download className="w-3.5 h-3.5 mr-1.5 text-blue-600" />
            Download CSV
          </a>
          <a
            href={agentApi.downloadCleanedUrl(selectedDatasetId, 'excel')}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center text-xs font-medium bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 shadow-xs px-3 py-2 rounded-lg transition-all"
          >
            <FileSpreadsheet className="w-3.5 h-3.5 mr-1.5 text-emerald-600" />
            Download Excel
          </a>
          <button
            onClick={() => navigate('/analysis')}
            className="flex items-center text-xs font-semibold bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-all shadow-xs"
          >
            Proceed to Data Analysis <ArrowRight className="w-3.5 h-3.5 ml-1.5" />
          </button>
        </div>
      </div>

      {/* Control Panel: Mode Selection & Execution */}
      <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4">
        <div className="flex items-center space-x-4 border-b border-slate-200 pb-4">
          <button
            onClick={() => setCleaningMode('auto')}
            className={`text-xs font-semibold px-4 py-2 rounded-lg transition-all ${
              cleaningMode === 'auto'
                ? 'bg-blue-600 text-white shadow-xs'
                : 'text-slate-600 hover:text-slate-900 bg-slate-50 border border-slate-200'
            }`}
          >
            Mode A: Automatic Cleaning (Recommended)
          </button>
          <button
            onClick={() => setCleaningMode('manual')}
            className={`text-xs font-semibold px-4 py-2 rounded-lg transition-all ${
              cleaningMode === 'manual'
                ? 'bg-blue-600 text-white shadow-xs'
                : 'text-slate-600 hover:text-slate-900 bg-slate-50 border border-slate-200'
            }`}
          >
            Mode B: Manual Operations
          </button>
        </div>

        {cleaningMode === 'auto' ? (
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 bg-slate-50 p-4 rounded-lg border border-slate-200">
            <div>
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                Autonomous Pipeline Execution
              </h4>
              <p className="text-xs text-slate-600 mt-1">
                Applies column standardization, whitespace stripping, row deduplication, median/mode imputation, and IQR outlier capping.
              </p>
            </div>
            <button
              onClick={handleExecuteCleaning}
              disabled={loading}
              className="text-xs font-semibold bg-emerald-600 hover:bg-emerald-700 text-white px-5 py-2.5 rounded-lg transition-all flex items-center shrink-0 shadow-xs"
            >
              {loading ? (
                <>
                  <Loader2 className="w-3.5 h-3.5 mr-2 animate-spin" /> Processing...
                </>
              ) : (
                <>
                  <Sparkles className="w-3.5 h-3.5 mr-2" /> Execute Auto Cleaning
                </>
              )}
            </button>
          </div>
        ) : (
          <div className="space-y-3 bg-slate-50 p-4 rounded-lg border border-slate-200">
            <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
              Configure Targeted Operation
            </h4>
            <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
              <select
                value={manualOperation.operation_type}
                onChange={(e) => setManualOperation({ ...manualOperation, operation_type: e.target.value })}
                className="bg-white border border-slate-300 text-slate-800 text-xs rounded-lg p-2.5 focus:ring-1 focus:ring-blue-500"
              >
                <option value="remove_duplicates">Remove Duplicates</option>
                <option value="handle_missing">Impute Missing Values</option>
                <option value="handle_outliers">Handle Outliers (IQR)</option>
                <option value="standardize_column_names">Standardize Column Names</option>
                <option value="strip_whitespace">Strip Whitespace</option>
                <option value="drop_columns">Drop Column</option>
              </select>

              <input
                type="text"
                placeholder="Column Name (e.g. Sales)"
                value={manualOperation.column}
                onChange={(e) => setManualOperation({ ...manualOperation, column: e.target.value })}
                className="bg-white border border-slate-300 text-slate-800 text-xs rounded-lg p-2.5 focus:ring-1 focus:ring-blue-500"
              />

              <select
                value={manualOperation.strategy}
                onChange={(e) => setManualOperation({ ...manualOperation, strategy: e.target.value })}
                className="bg-white border border-slate-300 text-slate-800 text-xs rounded-lg p-2.5 focus:ring-1 focus:ring-blue-500"
              >
                <option value="median">Median Imputation</option>
                <option value="mean">Mean Imputation</option>
                <option value="mode">Mode Imputation</option>
                <option value="cap">IQR Capping</option>
                <option value="drop">Drop Rows</option>
              </select>

              <button
                onClick={handleExecuteCleaning}
                disabled={loading}
                className="text-xs font-semibold bg-blue-600 hover:bg-blue-700 text-white rounded-lg p-2.5 transition-all flex items-center justify-center shadow-xs"
              >
                {loading ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : 'Apply Operation'}
              </button>
            </div>
          </div>
        )}

        {message && (
          <div
            className={`p-3 rounded-lg text-xs flex items-center ${
              message.type === 'success'
                ? 'bg-emerald-50 text-emerald-800 border border-emerald-200'
                : 'bg-red-50 text-red-800 border border-red-200'
            }`}
          >
            <CheckCircle2 className="w-4 h-4 mr-2 shrink-0 text-emerald-600" />
            {message.text}
          </div>
        )}
      </div>

      {/* Executive Cleaning Remediation Briefing */}
      {cleaningReport?.executive_summary && (
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-900 flex items-center">
              <Sparkles className="w-4 h-4 mr-2 text-indigo-600" />
              Executive Remediation & Cleaning Strategy Briefing
            </h3>
            {cleaningReport.generation_engine === 'live_llm' ? (
              <span className="inline-flex items-center text-[10px] font-semibold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-mono">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 mr-1 animate-pulse"></span>
                Synthesized by AI (openai/gpt-oss)
              </span>
            ) : (
              <span className="inline-flex items-center text-[10px] font-semibold px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 border border-slate-300 font-mono">
                Rule-Grounded Policy
              </span>
            )}
          </div>
          <div className="text-xs text-slate-700 leading-relaxed whitespace-pre-line bg-slate-50 border border-slate-200 p-4 rounded-lg">
            {cleaningReport.executive_summary}
          </div>
        </div>
      )}

      {/* Before-and-After Comparison Cards */}
      {cleaningReport?.comparison && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Row Deduplication
            </span>
            <div className="flex items-baseline space-x-2 mt-2">
              <span className="text-2xl font-bold text-slate-900">
                {cleaningReport.comparison.cleaned_rows}
              </span>
              <span className="text-xs text-slate-500">
                / {cleaningReport.comparison.original_rows} original
              </span>
            </div>
            <p className="text-xs text-emerald-600 mt-1 font-semibold">
              -{cleaningReport.comparison.rows_removed} duplicate rows removed
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Missing Values Remediated
            </span>
            <div className="flex items-baseline space-x-2 mt-2">
              <span className="text-2xl font-bold text-slate-900">
                {cleaningReport.comparison.cleaned_missing_cells}
              </span>
              <span className="text-xs text-slate-500">
                / {cleaningReport.comparison.original_missing_cells} original
              </span>
            </div>
            <p className="text-xs text-emerald-600 mt-1 font-semibold">
              +{cleaningReport.comparison.missing_cells_imputed_or_handled} data cells imputed
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-xs">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Columns Preserved
            </span>
            <div className="flex items-baseline space-x-2 mt-2">
              <span className="text-2xl font-bold text-slate-900">
                {cleaningReport.comparison.cleaned_columns}
              </span>
              <span className="text-xs text-slate-500">
                / {cleaningReport.comparison.original_columns} original
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-1">
              {cleaningReport.comparison.columns_removed} dropped
            </p>
          </div>
        </div>
      )}

      {/* Operations Applied Audit Log */}
      {cleaningReport?.operations_applied?.length > 0 && (
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-3">
          <h3 className="text-sm font-bold text-slate-900 flex items-center">
            <CheckCircle2 className="w-4 h-4 mr-2 text-emerald-600" />
            Operations Audit Log
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {cleaningReport.operations_applied.map((op, idx) => (
              <div
                key={idx}
                className="bg-slate-50 border border-slate-200 p-3 rounded-lg flex items-center justify-between text-xs"
              >
                <div>
                  <span className="font-semibold text-slate-900 capitalize">
                    {op.operation.replace(/_/g, ' ')}
                  </span>
                  <p className="text-[11px] text-slate-600 mt-0.5">
                    {op.details || `Column: ${op.column || 'All'} | Strategy: ${op.strategy || 'N/A'}`}
                  </p>
                </div>
                {op.records_affected !== undefined && (
                  <span className="text-[10px] font-mono text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200 font-semibold">
                    {op.records_affected} affected
                  </span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Cleaned Dataset Preview */}
      {previewCleaned?.rows && (
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-3">
          <h3 className="text-sm font-bold text-slate-900 flex items-center">
            <Table className="w-4 h-4 mr-2 text-blue-600" />
            Cleaned & Analysis-Ready Dataset Preview (First 10 Rows)
          </h3>
          <div className="overflow-x-auto border border-slate-200 rounded-lg">
            <table className="w-full text-left text-xs whitespace-nowrap">
              <thead className="bg-slate-50 text-slate-700 border-b border-slate-200 uppercase text-[10px]">
                <tr>
                  {previewCleaned.columns.map((c) => (
                    <th key={c} className="py-2.5 px-3 font-semibold">
                      {c}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-mono">
                {previewCleaned.rows.map((row, idx) => (
                  <tr key={idx} className="hover:bg-slate-50/80 transition-colors">
                    {previewCleaned.columns.map((col) => (
                      <td key={col} className="py-2 px-3 text-slate-700">
                        {String(row[col])}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
