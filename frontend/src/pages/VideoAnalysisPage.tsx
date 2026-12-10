import { useState, type ChangeEvent } from 'react';
import { Upload, AlertTriangle, CheckCircle2, Info, Loader2 } from 'lucide-react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { useAuth } from '../contexts/AuthContext';

interface FramePoint {
  frame_index: number;
  timestamp_seconds: number;
  faces_detected: number;
  suspicious_score: number | null;
}

interface VideoAnalysisResponse {
  job_id: string;
  overall_assessment: string;
  uncertainty_level: string;
  processing_time_ms: number;
  video_metadata: {
    duration_seconds: number;
    fps: number;
    resolution: { width: number; height: number };
    frames_sampled: number;
    faces_detected: number;
  };
  deepfake_analysis: {
    status: string;
    model_name: string | null;
    frame_timeline: FramePoint[];
    suspicious_segments: { timestamp_seconds: number; frame_index: number; score: number }[];
    limitations: string;
  };
}

export default function VideoAnalysisPage() {
  const { session } = useAuth();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<VideoAnalysisResponse | null>(null);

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
      setError('Please sign in first to upload and analyze videos.');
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

      const analyzeRes = await fetch(`${apiBase}/api/analyze/video/${fileId}`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${session.access_token}` },
      });

      if (!analyzeRes.ok) {
        const errData = await analyzeRes.json().catch(() => ({}));
        throw new Error(errData.detail || `Analysis failed (HTTP ${analyzeRes.status})`);
      }

      const analyzeData: VideoAnalysisResponse = await analyzeRes.json();
      setResult(analyzeData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unexpected error during video analysis.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Video Deepfake Analysis</h1>
        <p className="text-sm text-slate-400 mt-1">
          Upload MP4, MOV, or AVI videos for interval frame sampling, face detection, and temporal
          deepfake indicator analysis.
        </p>
      </div>

      <div className="glass-panel rounded-xl p-6">
        <div className="flex flex-col sm:flex-row items-center gap-4">
          <label className="flex-1 w-full flex items-center justify-center gap-3 px-4 py-6 border-2 border-dashed border-slate-700 hover:border-violet-500/60 rounded-xl cursor-pointer transition-colors">
            <Upload className="w-5 h-5 text-violet-400" />
            <span className="text-sm text-slate-300">
              {selectedFile ? selectedFile.name : 'Select a video (MP4, MOV, AVI)'}
            </span>
            <input
              type="file"
              accept=".mp4,.mov,.avi"
              onChange={handleFileChange}
              className="hidden"
            />
          </label>
          <button
            onClick={handleAnalyze}
            disabled={!selectedFile || loading}
            className="px-6 py-3 rounded-lg bg-violet-600 hover:bg-violet-500 disabled:opacity-50 text-white text-sm font-medium transition-colors flex items-center gap-2 shrink-0"
          >
            {loading && <Loader2 className="w-4 h-4 animate-spin" />}
            {loading ? 'Analyzing Video...' : 'Run Video Analysis'}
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
                <CheckCircle2 className="w-5 h-5 text-violet-400" />
                {result.overall_assessment}
              </div>
              <div className="text-xs text-slate-400 mt-1">
                Uncertainty: <span className="text-slate-200">{result.uncertainty_level}</span>{' '}
                &bull; Duration: {result.video_metadata.duration_seconds}s &bull; FPS:{' '}
                {result.video_metadata.fps} &bull; Sampled: {result.video_metadata.frames_sampled}{' '}
                frames &bull; Faces detected: {result.video_metadata.faces_detected}
              </div>
            </div>
          </div>

          {/* Frame Timeline */}
          <div className="glass-panel rounded-xl p-6">
            <h3 className="text-sm font-semibold text-white mb-4">
              Frame-by-Frame Timeline (Faces &amp; Deepfake Indicator Score)
            </h3>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={result.deepfake_analysis.frame_timeline}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="timestamp_seconds" stroke="#94a3b8" unit="s" />
                  <YAxis stroke="#94a3b8" />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0f172a',
                      borderColor: '#334155',
                      color: '#f8fafc',
                    }}
                  />
                  <Area
                    type="monotone"
                    dataKey="faces_detected"
                    stroke="#3b82f6"
                    fill="#3b82f6"
                    fillOpacity={0.2}
                    name="Faces Detected"
                  />
                  {result.deepfake_analysis.status === 'completed' && (
                    <Area
                      type="monotone"
                      dataKey="suspicious_score"
                      stroke="#8b5cf6"
                      fill="#8b5cf6"
                      fillOpacity={0.25}
                      name="Deepfake Score"
                    />
                  )}
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="glass-panel rounded-xl p-5 space-y-2">
            <h3 className="text-sm font-semibold text-white flex items-center gap-1.5">
              <Info className="w-4 h-4 text-violet-400" />
              Limitations &amp; Model Status
            </h3>
            <p className="text-xs text-slate-400 leading-relaxed">
              {result.deepfake_analysis.limitations}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
