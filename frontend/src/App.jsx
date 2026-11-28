import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { DatasetProvider } from './context/DatasetContext';
import { DashboardLayout } from './layouts/DashboardLayout';

import { OverviewPage } from './pages/OverviewPage';
import { DataImportPage } from './pages/DataImportPage';
import { DataProfilingPage } from './pages/DataProfilingPage';
import { DataCleaningPage } from './pages/DataCleaningPage';
import { DataAnalysisPage } from './pages/DataAnalysisPage';
import { BIDashboardPage } from './pages/BIDashboardPage';
import { AgentMonitorPage } from './pages/AgentMonitorPage';
import { ReportCenterPage } from './pages/ReportCenterPage';

export function App() {
  return (
    <DatasetProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<DashboardLayout />}>
            <Route index element={<OverviewPage />} />
            <Route path="import" element={<DataImportPage />} />
            <Route path="profiling" element={<DataProfilingPage />} />
            <Route path="cleaning" element={<DataCleaningPage />} />
            <Route path="analysis" element={<DataAnalysisPage />} />
            <Route path="dashboard" element={<BIDashboardPage />} />
            <Route path="agents" element={<AgentMonitorPage />} />
            <Route path="reports" element={<ReportCenterPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </DatasetProvider>
  );
}

export default App;
