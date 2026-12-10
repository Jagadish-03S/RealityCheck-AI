import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import DashboardLayout from './layouts/DashboardLayout';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import ImageAnalysisPage from './pages/ImageAnalysisPage';
import VideoAnalysisPage from './pages/VideoAnalysisPage';
import AudioAnalysisPage from './pages/AudioAnalysisPage';
import TextVerificationPage from './pages/TextVerificationPage';
import HistoryPage from './pages/HistoryPage';
import ReportsPage from './pages/ReportsPage';
import SettingsPage from './pages/SettingsPage';
import ProvenancePage from './pages/ProvenancePage';
import SourceInvestigationPage from './pages/SourceInvestigationPage';
import CrossModalPage from './pages/CrossModalPage';
import EvidenceVaultPage from './pages/EvidenceVaultPage';
import CasesPage from './pages/CasesPage';
import EvidenceGraphPage from './pages/EvidenceGraphPage';
import UrlScannerPage from './pages/UrlScannerPage';
import AssistantPage from './pages/AssistantPage';
import IntelligencePage from './pages/IntelligencePage';

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

        <Route element={<DashboardLayout />}>
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route
            path="/analyze/image"
            element={<ImageAnalysisPage />}
          />
          <Route path="/analyze/video" element={<VideoAnalysisPage />} />
          <Route path="/analyze/audio" element={<AudioAnalysisPage />} />
          <Route path="/analyze/text" element={<TextVerificationPage />} />
          <Route path="/reports" element={<ReportsPage />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="/provenance" element={<ProvenancePage />} />
          <Route path="/source" element={<SourceInvestigationPage />} />
          <Route path="/cross-modal" element={<CrossModalPage />} />
          <Route path="/vault" element={<EvidenceVaultPage />} />
          <Route path="/cases" element={<CasesPage />} />
          <Route path="/graph" element={<EvidenceGraphPage />} />
          <Route path="/url-scanner" element={<UrlScannerPage />} />
          <Route path="/assistant" element={<AssistantPage />} />
          <Route path="/intelligence" element={<IntelligencePage />} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
    </AuthProvider>
  );
}
