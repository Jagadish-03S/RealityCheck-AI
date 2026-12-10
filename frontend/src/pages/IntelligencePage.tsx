import { useEffect, useState } from 'react';
import { BarChart3 } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface IntelSummary {
  total_analyses: number;
  by_modality: Record<string, number>;
  by_assessment: Record<string, number>;
}

export default function IntelligencePage() {
  const { session } = useAuth();
  const [summary, setSummary] = useState<IntelSummary | null>(null);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  useEffect(() => {
    if (!session?.access_token) return;
    fetch(`${apiBase}/api/intelligence/summary`, {
      headers: { Authorization: `Bearer ${session.access_token}` },
    })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => setSummary(d));
  }, [session?.access_token, apiBase]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <BarChart3 className="w-6 h-6 text-blue-400" />
          Media Threat Intelligence
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Aggregated, privacy-preserving analytics from your completed forensic investigations.
        </p>
      </div>

      <div className="glass-panel rounded-xl p-6">
        {!summary ? (
          <p className="text-sm text-slate-400">Sign in to view your threat intelligence metrics.</p>
        ) : (
          <div className="space-y-4">
            <div className="text-lg font-semibold text-white">
              Total Completed Analyses: {summary.total_analyses}
            </div>
            <div className="text-xs text-slate-400">
              By Modality: {JSON.stringify(summary.by_modality)}
            </div>
            <div className="text-xs text-slate-400">
              By Assessment: {JSON.stringify(summary.by_assessment)}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
