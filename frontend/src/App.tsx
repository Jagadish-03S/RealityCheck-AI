import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import DashboardLayout from './layouts/DashboardLayout';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import ModulePlaceholderPage from './pages/ModulePlaceholderPage';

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
            element={
              <ModulePlaceholderPage
                title="Image Authenticity Analysis"
                description="AI-generated image classification, EXIF metadata, Error Level Analysis, and noise consistency."
              />
            }
          />
          <Route
            path="/analyze/video"
            element={
              <ModulePlaceholderPage
                title="Video Deepfake Analysis"
                description="FFmpeg frame extraction, face detection, and temporal deepfake analysis."
              />
            }
          />
          <Route
            path="/analyze/audio"
            element={
              <ModulePlaceholderPage
                title="Audio Authenticity Analysis"
                description="Waveform/spectrogram visualization, Librosa features, and synthetic speech detection."
              />
            }
          />
          <Route
            path="/analyze/text"
            element={
              <ModulePlaceholderPage
                title="Text & News Verification"
                description="Claim extraction, source retrieval, and contradiction analysis."
              />
            }
          />
          <Route
            path="/reports"
            element={
              <ModulePlaceholderPage
                title="Forensic Reports"
                description="Downloadable PDF forensic reports with SHA-256 hashes and evidence summaries."
              />
            }
          />
          <Route
            path="/history"
            element={
              <ModulePlaceholderPage
                title="Analysis History"
                description="Filterable history of your past media investigations."
              />
            }
          />
          <Route
            path="/settings"
            element={
              <ModulePlaceholderPage
                title="Settings"
                description="Profile, security, and model configuration."
              />
            }
          />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
    </AuthProvider>
  );
}
