import { useState, type ChangeEvent } from 'react';
import { Upload, AlertTriangle, CheckCircle2, Info, Loader2 } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface ImageAnalysisResponse {
  job_id: string;
  overall_assessment: string;
  uncertainty_level: string;
  processing_time_ms: number;
  ai_classification: {
    status: string;
    model_name: string | null;
    ai_generated_score: number | null;
    predictions: { label: string; score: number }[];
    reason?: string;
    limitations: string;
  };
  forensics: {
    dimensions: { width: number; height: number; format: string; mode: string };
    exif_data: { present: boolean; tags: Record<string, string>; note: string };
    ela_summary: {
      quality_used: number;
      mean_error: number;
      max_error: number;
      std_error: number;
      heatmap_base64_png: string;
      limitation: string;
    };
    noise_analysis: {
      available: boolean;
      grid?: string;
      mean_noise_std?: number;
      coefficient_of_variation?: number;
      limitation?: string;
      reason?: string;
    };
  };
}

export default function ImageAnalysisPage() {
  const { session } = useAuth();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ImageAnalysisResponse | null>(null);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setResult(null);
    setError(null);
  };

  const handleAnalyze = async () => {
    if (!selectedFile) return;
    if (!session?.access_token) {
      setError('Please sign in first to upload and analyze media.');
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

      const analyzeRes = await fetch(`${apiBase}/api/analyze/image/${fileId}`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${session.access_token}` },
      });

      if (!analyzeRes.ok) {
        const errData = await analyzeRes.json().catch(() => ({}));
        throw new Error(errData.detail || `Analysis failed (HTTP ${analyzeRes.status})`);
      }

      const analyzeData: ImageAnalysisResponse = await analyzeRes.json();
      setResult(analyzeData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unexpected error during analysis.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Image Authenticity Analysis</h1>
        <p className="text-sm text-slate-400 mt-1">
          Upload JPG, JPEG, PNG, or WEBP images for AI-generation classification, EXIF inspection,
          Error Level Analysis (ELA), and noise consistency checks.
        </p>
      </div>

      {/* Upload Box */}
      <div className="glass-panel rounded-xl p-6">
        <div className="flex flex-col sm:flex-row items-center gap-4">
          <label className="flex-1 w-full flex items-center justify-center gap-3 px-4 py-6 border-2 border-dashed border-slate-700 hover:border-blue-500/60 rounded-xl cursor-pointer transition-colors">
            <Upload className="w-5 h-5 text-blue-400" />
            <span className="text-sm text-slate-300">
              {selectedFile ? selectedFile.name : 'Select an image (JPG, PNG, WEBP)'}
            </span>
            <input
              type="file"
              accept=".jpg,.jpeg,.png,.webp"
              onChange={handleFileChange}
              className="hidden"
            />
          </label>
          <button
            onClick={handleAnalyze}
            disabled={!selectedFile || loading}
            className="px-6 py-3 rounded-lg bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white text-sm font-medium transition-colors flex items-center gap-2 shrink-0"
          >
            {loading && <Loader2 className="w-4 h-4 animate-spin" />}
            {loading ? 'Analyzing...' : 'Run Forensic Analysis'}
          </button>
        </div>

        {error && (
          <div className="mt-4 p-3 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-300 text-sm flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}
      </div>

      {/* Results */}
      {result && (
        <div className="space-y-6">
          {/* Assessment Banner */}
          <div className="glass-panel rounded-xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div className="text-xs uppercase tracking-wider text-slate-400">
                Overall Assessment
              </div>
              <div className="text-xl font-bold text-white mt-1 flex items-center gap-2">
                <CheckCircle2 className="w-5 h-5 text-blue-400" />
                {result.overall_assessment}
              </div>
              <div className="text-xs text-slate-400 mt-1">
                Uncertainty: <span className="text-slate-200 font-medium">{result.uncertainty_level}</span>{' '}
                &bull; Processing time: {result.processing_time_ms} ms
              </div>
            </div>
            {result.ai_classification.status === 'completed' &&
              result.ai_classification.ai_generated_score !== null && (
                <div className="text-right">
                  <div className="text-xs text-slate-400">AI-Generated Indicator Score</div>
                  <div className="text-2xl font-bold text-blue-400">
                    {(result.ai_classification.ai_generated_score * 100).toFixed(1)}%
                  </div>
                  <div className="text-xs text-slate-500">{result.ai_classification.model_name}</div>
                </div>
              )}
          </div>

          {/* Visual Comparison: Original vs ELA Heatmap */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {previewUrl && (
              <div className="glass-panel rounded-xl p-4">
                <h3 className="text-sm font-semibold text-white mb-3">Original Image</h3>
                <img
                  src={previewUrl}
                  alt="Original"
                  className="w-full max-h-80 object-contain rounded-lg bg-black/40"
                />
                <p className="text-xs text-slate-400 mt-2">
                  {result.forensics.dimensions.width} &times; {result.forensics.dimensions.height} px
                  ({result.forensics.dimensions.format})
                </p>
              </div>
            )}

            <div className="glass-panel rounded-xl p-4">
              <h3 className="text-sm font-semibold text-white mb-3">
                Error Level Analysis (ELA) Heatmap
              </h3>
              <img
                src={`data:image/png;base64,${result.forensics.ela_summary.heatmap_base64_png}`}
                alt="ELA Heatmap"
                className="w-full max-h-80 object-contain rounded-lg bg-black/40"
              />
              <p className="text-xs text-slate-400 mt-2">
                Mean Error: {result.forensics.ela_summary.mean_error} &bull; Max:{' '}
                {result.forensics.ela_summary.max_error}
              </p>
            </div>
          </div>

          {/* Limitations & EXIF */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="glass-panel rounded-xl p-5 space-y-2">
              <h3 className="text-sm font-semibold text-white">EXIF Metadata</h3>
              <p className="text-xs text-slate-400">{result.forensics.exif_data.note}</p>
              {result.forensics.exif_data.present && (
                <div className="mt-2 max-h-40 overflow-y-auto text-xs space-y-1">
                  {Object.entries(result.forensics.exif_data.tags).map(([k, v]) => (
                    <div key={k} className="flex justify-between gap-2 border-b border-slate-800 py-1">
                      <span className="text-slate-400">{k}</span>
                      <span className="text-slate-200 truncate">{v}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="glass-panel rounded-xl p-5 space-y-2">
              <h3 className="text-sm font-semibold text-white flex items-center gap-1.5">
                <Info className="w-4 h-4 text-blue-400" />
                Model &amp; Technique Limitations
              </h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                {result.ai_classification.limitations}
              </p>
              <p className="text-xs text-slate-400 leading-relaxed">
                {result.forensics.ela_summary.limitation}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
