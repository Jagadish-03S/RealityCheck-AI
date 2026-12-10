import { useState, type FormEvent } from 'react';
import { FileText, AlertTriangle, ExternalLink, Info, Loader2 } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface TextVerificationResponse {
  job_id: string;
  overall_assessment: string;
  uncertainty_level: string;
  processing_time_ms: number;
  claims: string[];
  entities: string[];
  style_indicators: {
    word_count: number;
    sentence_count: number;
    avg_sentence_length: number;
    lexical_diversity: number;
    limitation: string;
  };
  verification_status: string;
  sources: {
    claim_text: string;
    source_title: string;
    source_url: string;
    publication_date: string;
    alignment: string;
    snippet: string;
  }[];
  evidence_summary: string;
  limitations: string;
}

export default function TextVerificationPage() {
  const { session } = useAuth();
  const [text, setText] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<TextVerificationResponse | null>(null);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!session?.access_token) {
      setError('Please sign in first to verify text claims.');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const res = await fetch(`${apiBase}/api/analyze/text`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${session.access_token}`,
        },
        body: JSON.stringify({ text }),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Verification failed (HTTP ${res.status})`);
      }

      const data: TextVerificationResponse = await res.json();
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unexpected error during text verification.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Text &amp; News Verification</h1>
        <p className="text-sm text-slate-400 mt-1">
          Paste article text or claims to extract factual statements, entities, and retrieve
          supporting reference sources.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="glass-panel rounded-xl p-6 space-y-4">
        <textarea
          rows={6}
          required
          minLength={20}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Paste news excerpt, social media post, or factual claims (minimum 20 characters)..."
          className="w-full px-4 py-3 rounded-lg bg-slate-900/80 border border-slate-700 text-white text-sm focus:outline-none focus:border-indigo-500"
        />
        <div className="flex justify-end">
          <button
            type="submit"
            disabled={loading || text.trim().length < 20}
            className="px-6 py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-sm font-medium transition-colors flex items-center gap-2"
          >
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <FileText className="w-4 h-4" />}
            {loading ? 'Verifying...' : 'Verify Claims'}
          </button>
        </div>

        {error && (
          <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-300 text-sm flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}
      </form>

      {result && (
        <div className="space-y-6">
          <div className="glass-panel rounded-xl p-6">
            <div className="text-xs uppercase tracking-wider text-slate-400">Evidence Summary</div>
            <div className="text-lg font-semibold text-white mt-1">{result.evidence_summary}</div>
            <div className="text-xs text-slate-400 mt-1">
              Entities: {result.entities.length > 0 ? result.entities.join(', ') : 'None detected'}
            </div>
          </div>

          <div className="glass-panel rounded-xl p-6 space-y-3">
            <h3 className="text-sm font-semibold text-white">Retrieved Reference Sources</h3>
            {result.sources.length === 0 ? (
              <p className="text-xs text-slate-400">No reference sources retrieved.</p>
            ) : (
              <div className="space-y-3">
                {result.sources.map((src, idx) => (
                  <div key={idx} className="p-3 rounded-lg bg-slate-900/60 border border-slate-800">
                    <div className="flex items-center justify-between gap-2">
                      <a
                        href={src.source_url}
                        target="_blank"
                        rel="noreferrer"
                        className="text-sm font-medium text-indigo-400 hover:underline flex items-center gap-1"
                      >
                        {src.source_title}
                        <ExternalLink className="w-3.5 h-3.5" />
                      </a>
                      <span className="text-xs text-slate-500">{src.publication_date}</span>
                    </div>
                    <p className="text-xs text-slate-400 mt-1">{src.snippet}</p>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="glass-panel rounded-xl p-5 space-y-2">
            <h3 className="text-sm font-semibold text-white flex items-center gap-1.5">
              <Info className="w-4 h-4 text-indigo-400" />
              Writing Style &amp; Verification Limitations
            </h3>
            <p className="text-xs text-slate-400">
              Words: {result.style_indicators.word_count} &bull; Avg sentence length:{' '}
              {result.style_indicators.avg_sentence_length} &bull; Lexical diversity:{' '}
              {result.style_indicators.lexical_diversity}
            </p>
            <p className="text-xs text-slate-400">{result.style_indicators.limitation}</p>
            <p className="text-xs text-slate-400">{result.limitations}</p>
          </div>
        </div>
      )}
    </div>
  );
}
