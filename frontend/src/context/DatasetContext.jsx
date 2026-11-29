import React, { createContext, useContext, useState, useEffect } from 'react';
import { datasetApi, workflowApi } from '../services/api';

const DatasetContext = createContext();

export const DatasetProvider = ({ children }) => {
  const [datasets, setDatasets] = useState([]);
  const [selectedDatasetId, setSelectedDatasetId] = useState(null);
  const [selectedDataset, setSelectedDataset] = useState(null);
  const [activeWorkflow, setActiveWorkflow] = useState(null);
  const [isWorkflowRunning, setIsWorkflowRunning] = useState(false);
  const [loading, setLoading] = useState(false);

  // Refresh datasets from backend
  const refreshDatasets = async (selectId = null) => {
    try {
      setLoading(true);
      const res = await datasetApi.list();
      const list = res.data.datasets || [];
      setDatasets(list);

      const targetId = selectId || selectedDatasetId || (list.length > 0 ? list[0].dataset_id : null);
      if (targetId) {
        setSelectedDatasetId(targetId);
        const detail = await datasetApi.get(targetId);
        setSelectedDataset(detail.data);
      }
    } catch (err) {
      console.error('Failed to load datasets:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refreshDatasets();
  }, []);

  // When selectedDatasetId changes, load details
  const selectDataset = async (datasetId) => {
    try {
      setSelectedDatasetId(datasetId);
      const detail = await datasetApi.get(datasetId);
      setSelectedDataset(detail.data);

      // Check if workflow exists
      const wfRes = await workflowApi.latest(datasetId);
      if (wfRes.data.has_workflow) {
        setActiveWorkflow(wfRes.data.state);
      } else {
        setActiveWorkflow(null);
      }
    } catch (err) {
      console.error('Failed to select dataset:', err);
    }
  };

  // Trigger full workflow
  const triggerFullWorkflow = async (mode = 'auto') => {
    if (!selectedDatasetId) return;
    try {
      setIsWorkflowRunning(true);
      const res = await workflowApi.start(selectedDatasetId, { cleaning_mode: mode });
      if (res.data.status === 'success') {
        setActiveWorkflow(res.data.state);
        // Refresh dataset detail to capture processed_path
        const detail = await datasetApi.get(selectedDatasetId);
        setSelectedDataset(detail.data);
      }
      return res.data;
    } catch (err) {
      console.error('Workflow execution error:', err);
      throw err;
    } finally {
      setIsWorkflowRunning(false);
    }
  };

  // Trigger supervised workflow with high-level analytical goal
  const triggerSupervisedWorkflow = async (goal, config = {}) => {
    if (!selectedDatasetId || !goal) return;
    try {
      setIsWorkflowRunning(true);
      const res = await workflowApi.startSupervised(selectedDatasetId, { goal, ...config });
      if (res.data.status === 'success') {
        setActiveWorkflow(res.data.state);
        const detail = await datasetApi.get(selectedDatasetId);
        setSelectedDataset(detail.data);
      }
      return res.data;
    } catch (err) {
      console.error('Supervised workflow execution error:', err);
      throw err;
    } finally {
      setIsWorkflowRunning(false);
    }
  };

  return (
    <DatasetContext.Provider
      value={{
        datasets,
        selectedDatasetId,
        selectedDataset,
        selectDataset,
        refreshDatasets,
        activeWorkflow,
        setActiveWorkflow,
        isWorkflowRunning,
        triggerFullWorkflow,
        triggerSupervisedWorkflow,
        loading,
      }}
    >
      {children}
    </DatasetContext.Provider>
  );
};

export const useDataset = () => {
  const context = useContext(DatasetContext);
  if (!context) {
    throw new Error('useDataset must be used within a DatasetProvider');
  }
  return context;
};
