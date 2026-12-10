import { useState, type FormEvent } from 'react';
import { GitCompare, Loader2, Info } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface CrossModalResult {
  modality_pair: string;
  consistency_status: string;
  uncertainty: string;
  overlap_ratio?: number;
  shared_terms?: string[];
  limitation?: string;
}

export default function CrossModalPage() {
  const { session } = useAuth();
  const [captionText, setCaptionText] = useState('');
  const [referenceText, setReferenceText] = useState('');
  const [pairLabel, setPairLabel] = useState('image_text');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [results, setResults] = useState<CrossModalResult[]>([]);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!session?.access_token) {
      setError('Please sign in first.');
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${apiBase}/api/cross-modal/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${session.access_token}`,
        },
        body: JSON.stringify({
          caption_text: captionText,
          reference_text: referenceText,
          pair_label: pairLabel,
        }),
      });
      if (!res.ok) throw new Error('Cross-modal check failed');
      const data = await res.json();
      setResults(data.results || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error running cross-modal check');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <GitCompare className="w-6 h-6 text-blue-400" />
          Cross-Modal Consistency Engine
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Compare captions, transcripts, and media descriptions to surface contextual
          inconsistencies. Mismatches may reflect legitimate editing, dubbing, or subtitles.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="glass-panel rounded-xl p-6 space-y-4">
        <div>
          <label className="block text-xs font-medium text-slate-300 mb-1.5">Modality Pair</label>
          <select
            value={pairLabel}
            onChange={(e) => setPairLabel(e.target.value)}
            className="px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-sm text-white"
          >
            <option value="image_text">Image &amp; Accompanying Text</option>
            <option value="video_text">Video Captions &amp; Transcript</option>
            <option value="audio_text">Audio Transcript &amp; Provided Text</option>
          </select>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <textarea
            rows={4}
            required
            value={captionText}
            onChange={(e) => setCaptionText(e.target.value)}
            placeholder="Accompanying caption or claim..."
            className="w-full px-3.5 py-2.5 rounded-lg bg-slate-900/80 border border-slate-700 text-white text-sm"
          />
          <textarea
            rows={4}
            required
            value={referenceText}
            onChange={(e) => setReferenceText(e.target.value)}
            placeholder="Reference transcript or media description..."
            className="w-full px-3.5 py-2.5 rounded-lg bg-slate-900/80 border border-slate-700 text-white text-sm"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="px-6 py-2.5 rounded-lg bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white text-sm font-medium flex items-center gap-2"
        >
          {loading && <Loader2 className="w-4 h-4 animate-spin" />}
          Analyze Consistency
        </button>

        {error && <div className="text-sm text-rose-400">{error}</div>}
      </form>

      {results.map((r, i) => (
        <div key={i} className="glass-panel rounded-xl p-6 space-y-2">
          <div className="text-base font-semibold text-white">{r.consistency_status}</div>
          {r.overlap_ratio !== undefined && (
            <div className="text-xs text-slate-300">
              Term Overlap Ratio: {(r.overlap_ratio * 100).toFixed(1)}%
            </div>
          )}
          {r.limitation && (
            <div className="text-xs text-slate-400 flex items-center gap-1.5 pt-1">
              <Info className="w-3.5 h-3.5 text-blue-400 shrink-0" />
              {r.limitation}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
