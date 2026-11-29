import React, { useState, useEffect } from 'react';
import {
  UploadCloud,
  FileSpreadsheet,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Table,
  Layers,
  ArrowRight,
  Sparkles
} from 'lucide-react';
import { datasetApi } from '../services/api';
import { useDataset } from '../context/DatasetContext';
import { useNavigate } from 'react-router-dom';

export const DataImportPage = () => {
  const {
    datasets,
    selectedDataset,
    selectedDatasetId,
    selectDataset,
    refreshDatasets
  } = useDataset();

  const [uploading, setUploading] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [sheetName, setSheetName] = useState('');
  const [previewData, setPreviewData] = useState(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [dragActive, setDragActive] = useState(false);
  const [uploadMessage, setUploadMessage] = useState(null);
  const navigate = useNavigate();

  // Load preview when selectedDatasetId changes
  useEffect(() => {
    if (selectedDatasetId) {
      loadPreview(selectedDatasetId);
    }
  }, [selectedDatasetId]);

  const loadPreview = async (datasetId) => {
    try {
      setPreviewLoading(true);
      const res = await datasetApi.preview(datasetId, 10, false);
      setPreviewData(res.data);
    } catch (err) {
      console.error('Failed to load preview:', err);
    } finally {
      setPreviewLoading(false);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setSelectedFile(e.dataTransfer.files[0]);
    }
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!selectedFile) return;

    const formData = new FormData();
    formData.append('file', selectedFile);
    if (sheetName.trim()) {
      formData.append('sheet_name', sheetName.trim());
    }

    try {
      setUploading(true);
      setUploadMessage(null);
      const res = await datasetApi.upload(formData);
      setUploadMessage({
        type: 'success',
        text: `Successfully imported ${res.data.rows} rows and ${res.data.columns} columns.`
      });
      setSelectedFile(null);
      setSheetName('');
      await refreshDatasets(res.data.dataset_id);
    } catch (err) {
      setUploadMessage({
        type: 'error',
        text: err.response?.data?.detail || 'Import failed. Please check file format.'
      });
    } finally {
      setUploading(false);
    }
  };

  const handleLoadSample = async (sampleName) => {
    try {
      setUploading(true);
      const res = await datasetApi.loadSample(sampleName);
      setUploadMessage({
        type: 'success',
        text: `Loaded sample dataset '${sampleName}' successfully.`
      });
      await refreshDatasets(res.data.dataset.dataset_id);
    } catch (err) {
      setUploadMessage({
        type: 'error',
        text: err.response?.data?.detail || 'Failed to load sample dataset.'
      });
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Page Title */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 flex items-center">
            <UploadCloud className="w-5 h-5 mr-2.5 text-blue-600" />
            Data Import Agent
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Ingest structured files (CSV, XLSX, XLS), validate integrity, inspect sheets, and profile schemas.
          </p>
        </div>

        {selectedDataset && (
          <button
            onClick={() => navigate('/profiling')}
            className="flex items-center text-xs font-semibold bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-all shadow-xs"
          >
            Proceed to Profiling <ArrowRight className="w-3.5 h-3.5 ml-1.5" />
          </button>
        )}
      </div>

      {/* Grid: Upload Box & Sample Loaders */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Upload Form Box */}
        <div className="lg:col-span-2 bg-white border border-slate-200 rounded-xl p-6 shadow-xs">
          <h3 className="text-sm font-semibold text-slate-900 mb-4">
            Upload New Dataset
          </h3>

          <form onSubmit={handleUpload} className="space-y-4">
            {/* Drag & Drop Zone */}
            <div
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
              className={`border-2 border-dashed rounded-xl p-8 text-center transition-all ${
                dragActive
                  ? 'border-blue-500 bg-blue-50/50'
                  : 'border-slate-300 bg-slate-50/60 hover:border-slate-400 hover:bg-slate-50'
              }`}
            >
              <UploadCloud className="w-10 h-10 text-slate-400 mx-auto mb-3" />
              <p className="text-sm text-slate-700 font-medium">
                {selectedFile ? (
                  <span className="text-blue-600 font-semibold">{selectedFile.name}</span>
                ) : (
                  'Drag and drop your file here, or click to browse'
                )}
              </p>
              <p className="text-xs text-slate-500 mt-1">
                Supports CSV, XLSX, and XLS formats (up to 50MB)
              </p>
              <input
                type="file"
                accept=".csv,.xlsx,.xls"
                onChange={handleFileChange}
                className="hidden"
                id="file-upload"
              />
              <label
                htmlFor="file-upload"
                className="mt-4 inline-block text-xs font-semibold bg-white hover:bg-slate-50 text-slate-700 px-4 py-2 rounded-lg cursor-pointer border border-slate-300 shadow-xs transition-all"
              >
                Choose File
              </label>
            </div>

            {/* Optional Excel Worksheet input */}
            <div className="flex items-center space-x-3">
              <input
                type="text"
                placeholder="Worksheet Name (Optional, defaults to first sheet)"
                value={sheetName}
                onChange={(e) => setSheetName(e.target.value)}
                className="flex-1 bg-white border border-slate-300 text-slate-800 placeholder-slate-400 text-xs rounded-lg px-3 py-2.5 focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
              />
              <button
                type="submit"
                disabled={uploading || !selectedFile}
                className={`text-xs font-semibold px-5 py-2.5 rounded-lg transition-all flex items-center ${
                  uploading || !selectedFile
                    ? 'bg-slate-100 text-slate-400 border border-slate-200 cursor-not-allowed'
                    : 'bg-blue-600 hover:bg-blue-700 text-white shadow-xs'
                }`}
              >
                {uploading ? (
                  <>
                    <Loader2 className="w-3.5 h-3.5 mr-2 animate-spin" /> Ingesting...
                  </>
                ) : (
                  'Import Dataset'
                )}
              </button>
            </div>
          </form>

          {/* Feedback Message */}
          {uploadMessage && (
            <div
              className={`mt-4 p-3 rounded-lg text-xs flex items-center ${
                uploadMessage.type === 'success'
                  ? 'bg-emerald-50 text-emerald-800 border border-emerald-200'
                  : 'bg-red-50 text-red-800 border border-red-200'
              }`}
            >
              {uploadMessage.type === 'success' ? (
                <CheckCircle2 className="w-4 h-4 mr-2 shrink-0 text-emerald-600" />
              ) : (
                <AlertCircle className="w-4 h-4 mr-2 shrink-0 text-red-600" />
              )}
              {uploadMessage.text}
            </div>
          )}
        </div>

        {/* 1-Click Samples Box */}
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs flex flex-col justify-between">
          <div>
            <h3 className="text-sm font-semibold text-slate-900 mb-2">
              Ready-to-Use Datasets
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Pre-loaded realistic datasets covering diverse real-world analytics domains.
            </p>

            <div className="space-y-2.5">
              <button
                onClick={() => handleLoadSample('realtime_sales_excel')}
                disabled={uploading}
                className="w-full text-left p-3 rounded-lg bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-300 hover:border-blue-500 hover:shadow-xs transition-all group"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-blue-900 group-hover:text-blue-700 flex items-center">
                    ⭐ Real-Time Enterprise Sales 2026
                  </span>
                  <span className="text-[10px] text-blue-800 bg-blue-100 px-2 py-0.5 rounded font-mono font-bold">Excel (.xlsx)</span>
                </div>
                <p className="text-[11px] text-slate-600 mt-1">
                  Faculty Demonstration Dataset: 362 transactions, Indian metros (Hyderabad, Bangalore, Mumbai), high-tech revenue, outliers & trends.
                </p>
              </button>

              <button
                onClick={() => handleLoadSample('milk_large_excel')}
                disabled={uploading}
                className="w-full text-left p-3 rounded-lg bg-gradient-to-r from-emerald-50 to-teal-50 border border-emerald-300 hover:border-emerald-500 hover:shadow-xs transition-all group"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-emerald-900 group-hover:text-emerald-700 flex items-center">
                    🥛 Large-Scale Dairy & Milk Sales (3,500+ Rows)
                  </span>
                  <span className="text-[10px] text-emerald-800 bg-emerald-100 px-2 py-0.5 rounded font-mono font-bold">Excel (.xlsx)</span>
                </div>
                <p className="text-[11px] text-slate-600 mt-1">
                  High-Volume Supply Chain: 3,504 records, 23 metrics (Liters, Fat %, SNF %, Anand/Warangal centers, Cold-Chain temp, ₹ Revenue & Profit).
                </p>
              </button>

              <button
                onClick={() => handleLoadSample('ecommerce')}
                disabled={uploading}
                className="w-full text-left p-3 rounded-lg bg-slate-50/80 border border-slate-200 hover:border-amber-300 hover:bg-amber-50/30 transition-all group"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-slate-800 group-hover:text-amber-600">
                    Retail E-Commerce Orders
                  </span>
                  <span className="text-[10px] text-slate-500 font-mono">19 cols</span>
                </div>
                <p className="text-[11px] text-slate-500 mt-1">
                  Real-world dirty orders dataset with nulls, typos, and negative prices.
                </p>
              </button>

              <button
                onClick={() => handleLoadSample('dairy_excel')}
                disabled={uploading}
                className="w-full text-left p-3 rounded-lg bg-slate-50/80 border border-slate-200 hover:border-teal-300 hover:bg-teal-50/30 transition-all group"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-slate-800 group-hover:text-teal-600">
                    Dairy Operations Workbook
                  </span>
                  <span className="text-[10px] text-teal-700 bg-teal-100 px-1.5 py-0.5 rounded font-mono">3 sheets</span>
                </div>
                <p className="text-[11px] text-slate-500 mt-1">
                  DailyCollection, QualityMetricsSummary, and AuditTrail issues.
                </p>
              </button>

              <button
                onClick={() => handleLoadSample('sales')}
                disabled={uploading}
                className="w-full text-left p-3 rounded-lg bg-slate-50/80 border border-slate-200 hover:border-blue-300 hover:bg-blue-50/30 transition-all group"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-slate-800 group-hover:text-blue-600">
                    Sales & Transactions
                  </span>
                  <span className="text-[10px] text-slate-500 font-mono">500 rows</span>
                </div>
                <p className="text-[11px] text-slate-500 mt-1">
                  Orders, profit margins, discounts, dates & regions.
                </p>
              </button>

              <button
                onClick={() => handleLoadSample('sales_excel')}
                disabled={uploading}
                className="w-full text-left p-3 rounded-lg bg-slate-50/80 border border-slate-200 hover:border-cyan-300 hover:bg-cyan-50/30 transition-all group"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-slate-800 group-hover:text-cyan-600">
                    Sales Multi-Sheet Workbook
                  </span>
                  <span className="text-[10px] text-cyan-700 bg-cyan-100 px-1.5 py-0.5 rounded font-mono">2 sheets</span>
                </div>
                <p className="text-[11px] text-slate-500 mt-1">
                  Excel file with Transactions and RegionalTargets sheets.
                </p>
              </button>

              <button
                onClick={() => handleLoadSample('student')}
                disabled={uploading}
                className="w-full text-left p-3 rounded-lg bg-slate-50/80 border border-slate-200 hover:border-emerald-300 hover:bg-emerald-50/30 transition-all group"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-slate-800 group-hover:text-emerald-600">
                    Student Academic Performance
                  </span>
                  <span className="text-[10px] text-slate-500 font-mono">350 rows</span>
                </div>
                <p className="text-[11px] text-slate-500 mt-1">
                  GPA, attendance, study hours, and exam marks.
                </p>
              </button>

              <button
                onClick={() => handleLoadSample('employee')}
                disabled={uploading}
                className="w-full text-left p-3 rounded-lg bg-slate-50/80 border border-slate-200 hover:border-purple-300 hover:bg-purple-50/30 transition-all group"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-slate-800 group-hover:text-purple-600">
                    Employee HR Analytics
                  </span>
                  <span className="text-[10px] text-slate-500 font-mono">400 rows</span>
                </div>
                <p className="text-[11px] text-slate-500 mt-1">
                  Salaries, ratings, satisfaction, attrition & departments.
                </p>
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Dataset Metadata & Column Classification */}
      {selectedDataset && (
        <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-xs space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between pb-4 border-b border-slate-200 gap-2">
            <div>
              <h3 className="text-sm font-bold text-slate-900 flex items-center">
                <FileSpreadsheet className="w-4 h-4 mr-2 text-blue-600" />
                {selectedDataset.filename}
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Format: <span className="font-semibold text-slate-700">{selectedDataset.file_format}</span> |
                Total Records: <span className="font-semibold text-slate-700">{selectedDataset.rows}</span> |
                Columns: <span className="font-semibold text-slate-700">{selectedDataset.columns}</span>
                {selectedDataset.selected_sheet && ` | Sheet: ${selectedDataset.selected_sheet}`}
              </p>
            </div>

            <div className="flex items-center space-x-2">
              <span className="text-xs bg-slate-100 text-slate-700 border border-slate-200 font-mono px-3 py-1 rounded-lg">
                ID: {selectedDataset.dataset_id}
              </span>
            </div>
          </div>

          {/* Column Classification Breakdown */}
          {selectedDataset.column_types_summary && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <div className="bg-slate-50 border border-slate-200 rounded-lg p-3">
                <span className="text-[11px] font-semibold text-blue-700 uppercase tracking-wider">
                  Numerical Features ({selectedDataset.column_types_summary.numerical?.length || 0})
                </span>
                <p className="text-xs text-slate-700 mt-1 font-mono">
                  {selectedDataset.column_types_summary.numerical?.join(', ') || 'None'}
                </p>
              </div>

              <div className="bg-slate-50 border border-slate-200 rounded-lg p-3">
                <span className="text-[11px] font-semibold text-emerald-700 uppercase tracking-wider">
                  Categorical Features ({selectedDataset.column_types_summary.categorical?.length || 0})
                </span>
                <p className="text-xs text-slate-700 mt-1 font-mono">
                  {selectedDataset.column_types_summary.categorical?.join(', ') || 'None'}
                </p>
              </div>

              <div className="bg-slate-50 border border-slate-200 rounded-lg p-3">
                <span className="text-[11px] font-semibold text-purple-700 uppercase tracking-wider">
                  Datetime Features ({selectedDataset.column_types_summary.datetime?.length || 0})
                </span>
                <p className="text-xs text-slate-700 mt-1 font-mono">
                  {selectedDataset.column_types_summary.datetime?.join(', ') || 'None'}
                </p>
              </div>
            </div>
          )}

          {/* Raw Dataset Preview Table */}
          <div className="pt-2">
            <h4 className="text-xs font-semibold text-slate-700 uppercase tracking-wider mb-2 flex items-center">
              <Table className="w-3.5 h-3.5 mr-1.5 text-blue-600" />
              Dataset Preview (First 10 Rows)
            </h4>

            {previewLoading ? (
              <div className="py-8 text-center text-xs text-slate-500">
                <Loader2 className="w-5 h-5 mx-auto animate-spin mb-2 text-blue-600" />
                Loading preview data...
              </div>
            ) : previewData?.rows ? (
              <div className="overflow-x-auto border border-slate-200 rounded-lg">
                <table className="w-full text-left text-xs whitespace-nowrap">
                  <thead className="bg-slate-50 text-slate-700 border-b border-slate-200 uppercase text-[10px]">
                    <tr>
                      {previewData.columns.map((c) => (
                        <th key={c} className="py-2.5 px-3 font-semibold">
                          {c}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 font-mono">
                    {previewData.rows.map((row, idx) => (
                      <tr key={idx} className="hover:bg-slate-50/80 transition-colors">
                        {previewData.columns.map((col) => (
                          <td key={col} className="py-2 px-3 text-slate-700">
                            {row[col] !== null && row[col] !== undefined ? String(row[col]) : (
                              <span className="text-red-500 font-semibold italic">null</span>
                            )}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : null}
          </div>
        </div>
      )}
    </div>
  );
};
