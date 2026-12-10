import { useState, type ChangeEvent } from 'react';
import { Search, Upload, Loader2 } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface SourceResponse {
  perceptual_dhash: string;
  internal_matches: { file_id: string; hamming_distance: number; similarity_score: number }[];
  external_search: { status: string; note: string };
}

export default function SourceInvestigationPage() {
  const { session } = useAuth();
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<SourceResponse | null>(null);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  const handleInvestigate = async () => {
    if (!file || !session?.access_token) {
      setError('Please sign in and select an image.');
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const form = new FormData();
      form.append('file', file);
      const up = await fetch(`${apiBase}/api/upload`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${session.access_token}` },
        body: form,
      });
      if (!up.ok) throw new Error('Upload failed');
      const upData = await up.json();

      const res = await fetch(`${apiBase}/api/source/investigate/${upData.file.id}`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${session.access_token}` },
      });
      if (!res.ok) throw new Error('Source investigation failed');
      setResult(await res.json());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error investigating source');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Source &amp; Reverse-Image Investigation</h1>
        <p className="text-sm text-slate-400 mt-1">
          Compute perceptual hashes (dHash) to detect duplicate or similar images in your workspace.
        </p>
      </div>

      <div className="glass-panel rounded-xl p-6 flex flex-col sm:flex-row items-center gap-4">
        <label className="flex-1 w-full flex items-center justify-center gap-3 px-4 py-6 border-2 border-dashed border-slate-700 rounded-xl cursor-pointer">
          <Upload className="w-5 h-5 text-violet-400" />
          <span className="text-sm text-slate-300">{file ? file.name : 'Select image file'}</span>
          <input
            type="file"
            accept=".jpg,.jpeg,.png,.webp"
            onChange={(e: ChangeEvent<HTMLInputElement>) => setFile(e.target.files?.[0] || null)}
            className="hidden"
          />
        </label>
        <button
          onClick={handleInvestigate}
          disabled={!file || loading}
          className="px-6 py-3 rounded-lg bg-violet-600 hover:bg-violet-500 disabled:opacity-50 text-white text-sm font-medium flex items-center gap-2"
        >
          {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
          Investigate Source
        </button>
      </div>

      {error && <div className="text-sm text-rose-400">{error}</div>}

      {result && (
        <div className="glass-panel rounded-xl p-6 space-y-3">
          <div className="text-sm text-white">
            Perceptual dHash: <code className="text-blue-400">{result.perceptual_dhash}</code>
          </div>
          <div className="text-xs text-slate-400">
            Internal similar/duplicate matches found: {result.internal_matches.length}
          </div>
          <div className="text-xs text-slate-400">{result.external_search.note}</div>
        </div>
      )}
    </div>
  );
}
