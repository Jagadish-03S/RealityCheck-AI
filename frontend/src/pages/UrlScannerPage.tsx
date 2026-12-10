import { useState, type FormEvent } from 'react';
import { Globe, Loader2, AlertTriangle } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface UrlScanResult {
  target_url: string;
  domain: string;
  risk_indicators: string[];
  tls_info: { available: boolean; notAfter?: string; error?: string };
  redirect_chain: { status: number; url: string }[];
}

export default function UrlScannerPage() {
  const { session } = useAuth();
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<UrlScanResult | null>(null);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  const handleScan = async (e: FormEvent) => {
    e.preventDefault();
    if (!session?.access_token) {
      setError('Please sign in first.');
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${apiBase}/api/url/scan`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${session.access_token}`,
        },
        body: JSON.stringify({ url }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || 'URL scan failed');
      }
      setResult(await res.json());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error scanning URL');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <Globe className="w-6 h-6 text-cyan-400" />
          URL &amp; Website Security Analyzer
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          SSRF-protected inspection of domain patterns, TLS certificates, and redirect chains.
        </p>
      </div>

      <form onSubmit={handleScan} className="glass-panel rounded-xl p-6 flex gap-3">
        <input
          type="url"
          required
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="https://example.com"
          className="flex-1 px-3.5 py-2.5 rounded-lg bg-slate-900 border border-slate-700 text-sm text-white"
        />
        <button
          type="submit"
          disabled={loading}
          className="px-6 py-2.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 text-white text-sm font-medium flex items-center gap-2"
        >
          {loading && <Loader2 className="w-4 h-4 animate-spin" />}
          Scan URL
        </button>
      </form>

      {error && (
        <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-300 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          {error}
        </div>
      )}

      {result && (
        <div className="glass-panel rounded-xl p-6 space-y-3 text-sm">
          <div className="text-white font-semibold">Domain: {result.domain}</div>
          <div className="text-xs text-slate-400">
            TLS Available: {result.tls_info.available ? `Yes (Expires: ${result.tls_info.notAfter})` : 'No'}
          </div>
          <div className="text-xs text-slate-300">
            Risk Indicators: {result.risk_indicators.length > 0 ? result.risk_indicators.join(' | ') : 'None detected'}
          </div>
        </div>
      )}
    </div>
  );
}
