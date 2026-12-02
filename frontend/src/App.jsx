import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { useFilters } from "./hooks/useFilters";
import { useTheme } from "./hooks/useTheme";
import { DashboardLayout } from "./layouts/DashboardLayout";
import { AccidentAnalysisPage } from "./pages/AccidentAnalysisPage";
import { DashboardPage } from "./pages/DashboardPage";
import { DatasetManagementPage } from "./pages/DatasetManagementPage";
import { LocationAnalysisPage } from "./pages/LocationAnalysisPage";
import { MachineLearningPage } from "./pages/MachineLearningPage";
import { ReportsPage } from "./pages/ReportsPage";
import { RiskDetectionPage } from "./pages/RiskDetectionPage";
import { SettingsPage } from "./pages/SettingsPage";
import { TimeAnalysisPage } from "./pages/TimeAnalysisPage";

export default function App() {
  const { preference, resolvedTheme, setPreference, toggleTwoState } = useTheme();
  const filterState = useFilters();

  const activeDataset = filterState.datasets.find(
    (d) => String(d.id) === String(filterState.filters.dataset_id)
  );

  return (
    <BrowserRouter>
      <DashboardLayout
        activeDatasetName={activeDataset?.name}
        datasets={filterState.datasets}
        activeDatasetId={filterState.filters.dataset_id}
        onSelectDataset={(id) => filterState.updateFilter("dataset_id", id)}
        resolvedTheme={resolvedTheme}
        onToggleTheme={toggleTwoState}
      >
        <Routes>
          <Route path="/" element={<DashboardPage {...filterState} />} />
          <Route path="/accidents" element={<AccidentAnalysisPage {...filterState} />} />
          <Route path="/time" element={<TimeAnalysisPage {...filterState} />} />
          <Route path="/locations" element={<LocationAnalysisPage {...filterState} />} />
          <Route path="/risk" element={<RiskDetectionPage {...filterState} />} />
          <Route path="/ml" element={<MachineLearningPage {...filterState} />} />
          <Route path="/datasets" element={<DatasetManagementPage {...filterState} />} />
          <Route path="/reports" element={<ReportsPage {...filterState} />} />
          <Route
            path="/settings"
            element={
              <SettingsPage
                preference={preference}
                resolvedTheme={resolvedTheme}
                setPreference={setPreference}
              />
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </DashboardLayout>
    </BrowserRouter>
  );
}
