import { useState, type ChangeEvent } from 'react';
import { Upload, AlertTriangle, CheckCircle2, Info, Loader2 } from 'lucide-react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { useAuth } from '../contexts/AuthContext';

interface AudioAnalysisResponse {
  job_id: string;
  overall_assessment: string;
  uncertainty_level: string;
  processing_time_ms: number;
  audio_features: {
    duration_seconds: number;
    sample_rate: number;
    spectral_features: {
      mean_rms: number;
      mean_zcr: number;
      mean_spectral_centroid_hz: number;
    };
    vad_segments: { start_seconds: number; end_seconds: number }[];
    waveform: { time_seconds: number; amplitude: number }[];
  };
  speech_classification: {
    status: string;
    model_name: string | null;
    synthetic_speech_score: number | null;
    limitations: string;
  };
}

export default function AudioAnalysisPage() {
  const { session } = useAuth();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AudioAnalysisResponse | null>(null);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setSelectedFile(file);
    setResult(null);
    setError(null);
  };

  const handleAnalyze = async () => {
    if (!selectedFile) return;
    if (!session?.access_token) {
      setError('Please sign in first to upload and analyze audio.');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);

      const uploadRes = await fetch(`${apiBase}/api/upload`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${session.access_token}` },
        body: formData,
      });

      if (!uploadRes.ok) {
        const errData = await uploadRes.json().catch(() => ({}));
        throw new Error(errData.detail || `Upload failed (HTTP ${uploadRes.status})`);
      }

      const uploadData = await uploadRes.json();
      const fileId = uploadData.file.id;

      const analyzeRes = await fetch(`${apiBase}/api/analyze/audio/${fileId}`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${session.access_token}` },
      });

      if (!analyzeRes.ok) {
        const errData = await analyzeRes.json().catch(() => ({}));
        throw new Error(errData.detail || `Analysis failed (HTTP ${analyzeRes.status})`);
      }

      const analyzeData: AudioAnalysisResponse = await analyzeRes.json();
      setResult(analyzeData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unexpected error during audio analysis.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Audio Authenticity Analysis</h1>
        <p className="text-sm text-slate-400 mt-1">
          Upload WAV, MP3, or M4A audio for waveform inspection, Librosa spectral features, Voice
          Activity Detection, and synthetic speech classification.
        </p>
      </div>

      <div className="glass-panel rounded-xl p-6">
        <div className="flex flex-col sm:flex-row items-center gap-4">
          <label className="flex-1 w-full flex items-center justify-center gap-3 px-4 py-6 border-2 border-dashed border-slate-700 hover:border-cyan-500/60 rounded-xl cursor-pointer transition-colors">
            <Upload className="w-5 h-5 text-cyan-400" />
            <span className="text-sm text-slate-300">
              {selectedFile ? selectedFile.name : 'Select audio (WAV, MP3, M4A)'}
            </span>
            <input
              type="file"
              accept=".wav,.mp3,.m4a"
              onChange={handleFileChange}
              className="hidden"
            />
          </label>
          <button
            onClick={handleAnalyze}
            disabled={!selectedFile || loading}
            className="px-6 py-3 rounded-lg bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 text-white text-sm font-medium transition-colors flex items-center gap-2 shrink-0"
          >
            {loading && <Loader2 className="w-4 h-4 animate-spin" />}
            {loading ? 'Analyzing Audio...' : 'Run Audio Analysis'}
          </button>
        </div>

        {error && (
          <div className="mt-4 p-3 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-300 text-sm flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}
      </div>

      {result && (
        <div className="space-y-6">
          <div className="glass-panel rounded-xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div className="text-xs uppercase tracking-wider text-slate-400">
                Overall Assessment
              </div>
              <div className="text-xl font-bold text-white mt-1 flex items-center gap-2">
                <CheckCircle2 className="w-5 h-5 text-cyan-400" />
                {result.overall_assessment}
              </div>
              <div className="text-xs text-slate-400 mt-1">
                Duration: {result.audio_features.duration_seconds}s &bull; Sample Rate:{' '}
                {result.audio_features.sample_rate} Hz &bull; Spectral Centroid:{' '}
                {result.audio_features.spectral_features.mean_spectral_centroid_hz} Hz
              </div>
            </div>
          </div>

          <div className="glass-panel rounded-xl p-6">
            <h3 className="text-sm font-semibold text-white mb-4">Waveform</h3>
            <div className="h-56 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={result.audio_features.waveform}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="time_seconds" stroke="#94a3b8" unit="s" />
                  <YAxis stroke="#94a3b8" domain={[-1, 1]} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0f172a',
                      borderColor: '#334155',
                      color: '#f8fafc',
                    }}
                  />
                  <Line
                    type="monotone"
                    dataKey="amplitude"
                    stroke="#06b6d4"
                    dot={false}
                    strokeWidth={1.5}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="glass-panel rounded-xl p-5 space-y-2">
            <h3 className="text-sm font-semibold text-white flex items-center gap-1.5">
              <Info className="w-4 h-4 text-cyan-400" />
              Limitations &amp; Model Status
            </h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              {result.speech_classification.limitations}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
