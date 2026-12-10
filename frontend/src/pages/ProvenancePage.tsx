import { useState, type ChangeEvent } from 'react';
import { ShieldAlert, ShieldCheck, ShieldQuestion, Upload, Loader2 } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface ProvenanceResponse {
  provenance_state:
    | 'Verified provenance'
    | 'Invalid or unverifiable provenance'
    | 'No provenance information found';
  c2pa_library_available: boolean;
  creator_info: Record<string, unknown>;
  note: string;
}

export default function ProvenancePage() {
  const { session } = useAuth();
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ProvenanceResponse | null>(null);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  const handleCheck = async () => {
    if (!file || !session?.access_token) {
      setError('Please sign in and select a file.');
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

      const res = await fetch(`${apiBase}/api/provenance/${upData.file.id}`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${session.access_token}` },
      });
      if (!res.ok) throw new Error('Provenance check failed');
      setResult(await res.json());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error checking provenance');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Content Provenance &amp; C2PA</h1>
        <p className="text-sm text-slate-400 mt-1">
          Inspect C2PA Content Credentials, signed manifests, and editing history. Missing
          provenance is never treated as proof of manipulation.
        </p>
      </div>

      <div className="glass-panel rounded-xl p-6 flex flex-col sm:flex-row items-center gap-4">
        <label className="flex-1 w-full flex items-center justify-center gap-3 px-4 py-6 border-2 border-dashed border-slate-700 rounded-xl cursor-pointer">
          <Upload className="w-5 h-5 text-blue-400" />
          <span className="text-sm text-slate-300">{file ? file.name : 'Select media file'}</span>
          <input
            type="file"
            onChange={(e: ChangeEvent<HTMLInputElement>) => setFile(e.target.files?.[0] || null)}
            className="hidden"
          />
        </label>
        <button
          onClick={handleCheck}
          disabled={!file || loading}
          className="px-6 py-3 rounded-lg bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white text-sm font-medium flex items-center gap-2"
        >
          {loading && <Loader2 className="w-4 h-4 animate-spin" />}
          Verify Provenance
        </button>
      </div>

      {error && <div className="text-sm text-rose-400">{error}</div>}

      {result && (
        <div className="glass-panel rounded-xl p-6 space-y-3">
          <div className="flex items-center gap-2 text-lg font-semibold text-white">
            {result.provenance_state === 'Verified provenance' && (
              <ShieldCheck className="w-5 h-5 text-emerald-400" />
            )}
            {result.provenance_state === 'Invalid or unverifiable provenance' && (
              <ShieldAlert className="w-5 h-5 text-rose-400" />
            )}
            {result.provenance_state === 'No provenance information found' && (
              <ShieldQuestion className="w-5 h-5 text-slate-400" />
            )}
            {result.provenance_state}
          </div>
          <p className="text-xs text-slate-400">{result.note}</p>
        </div>
      )}
    </div>
  );
}
