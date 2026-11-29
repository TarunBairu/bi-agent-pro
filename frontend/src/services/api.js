import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const datasetApi = {
  list: () => api.get('/datasets'),
  get: (id) => api.get(`/datasets/${id}`),
  preview: (id, limit = 25, useCleaned = true) => 
    api.get(`/datasets/${id}/preview?limit=${limit}&use_cleaned=${useCleaned}`),
  upload: (formData) => api.post('/datasets/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
  loadSample: (sampleName) => api.post(`/datasets/load-sample/${sampleName}`),
};

export const agentApi = {
  profile: (datasetId) => api.get(`/datasets/${datasetId}/profile`),
  runProfiling: (datasetId) => api.post(`/agents/profiling/${datasetId}`),
  
  cleaningReport: (datasetId) => api.get(`/datasets/${datasetId}/cleaning-report`),
  runCleaning: (datasetId, config = { mode: 'auto' }) => 
    api.post(`/agents/cleaning/${datasetId}`, config),
  
  downloadCleanedUrl: (datasetId, format = 'csv') => 
    `http://127.0.0.1:8000/api/datasets/${datasetId}/download?format=${format}`,
  
  analysis: (datasetId) => api.get(`/datasets/${datasetId}/analysis`),
  runAnalysis: (datasetId, config = {}) => 
    api.post(`/agents/analysis/${datasetId}`, config),
  
  dashboard: (datasetId) => api.get(`/datasets/${datasetId}/dashboard`),
  runDashboard: (datasetId) => api.post(`/agents/dashboard/${datasetId}`),
  chatWithDataset: (datasetId, query) => api.post(`/datasets/${datasetId}/chat`, { query }),
  runAutonomousAgent: (datasetId, goal, maxSteps = 6) =>
    api.post(`/agents/datasets/${datasetId}/autonomous-agent`, { goal, max_steps: maxSteps }),
};

export const workflowApi = {
  start: (datasetId, config = { cleaning_mode: 'auto' }) => 
    api.post(`/workflow/start/${datasetId}`, config),
  startSupervised: (datasetId, config = {}) =>
    api.post(`/workflow/supervised/${datasetId}`, config),
  status: (workflowId) => api.get(`/workflow/${workflowId}/status`),
  logs: (workflowId) => api.get(`/workflow/${workflowId}/logs`),
  latest: (datasetId) => api.get(`/workflow/latest/${datasetId}`),
  summary: () => api.get('/workflow/active/summary'),
};

export const reportApi = {
  pdfUrl: (datasetId, reportType = 'complete') => 
    `http://127.0.0.1:8000/api/reports/${datasetId}/pdf?report_type=${reportType}`,
  excelUrl: (datasetId) => 
    `http://127.0.0.1:8000/api/reports/${datasetId}/excel`,
};

export const overviewApi = {
  stats: () => api.get('/overview/stats'),
  health: () => api.get('/health'),
};

export default api;
