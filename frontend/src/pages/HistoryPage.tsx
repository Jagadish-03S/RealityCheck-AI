import { useEffect, useState } from 'react';
import { History, FileDown, Trash2 } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface AnalysisJob {
  id: string;
  analysis_type: string;
  status: string;
  overall_assessment: string | null;
  uncertainty_level: string | null;
  created_at: string;
}

export default function HistoryPage() {
  const { session } = useAuth();
  const [jobs, setJobs] = useState<AnalysisJob[]>([]);
  const [typeFilter, setTypeFilter] = useState('');
  const [loading, setLoading] = useState(false);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  const fetchHistory = async () => {
    if (!session?.access_token) return;
    setLoading(true);
    const params = new URLSearchParams();
    if (typeFilter) params.set('analysis_type', typeFilter);

    const res = await fetch(`${apiBase}/api/analysis/history?${params.toString()}`, {
      headers: { Authorization: `Bearer ${session.access_token}` },
    });
    if (res.ok) {
      const data = await res.json();
      setJobs(data.analyses || []);
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchHistory();
  }, [session?.access_token, typeFilter]);

  const handleGenerateReport = async (jobId: string) => {
    if (!session?.access_token) return;
    const res = await fetch(`${apiBase}/api/reports/generate/${jobId}`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${session.access_token}` },
    });
    if (res.ok) {
      const data = await res.json();
      window.open(`${apiBase}/api/reports/${data.report.id}`, '_blank');
    }
  };

  const handleDelete = async (jobId: string) => {
    if (!session?.access_token) return;
    const res = await fetch(`${apiBase}/api/analysis/${jobId}`, {
      method: 'DELETE',
      headers: { Authorization: `Bearer ${session.access_token}` },
    });
    if (res.ok) {
      setJobs((prev) => prev.filter((j) => j.id !== jobId));
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2">
            <History className="w-6 h-6 text-blue-400" />
            Analysis History
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Review past investigations, filter by modality, and export PDF forensic reports.
          </p>
        </div>

        <select
          value={typeFilter}
          onChange={(e) => setTypeFilter(e.target.value)}
          className="px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-sm text-slate-200"
        >
          <option value="">All Modalities</option>
          <option value="image">Image</option>
          <option value="video">Video</option>
          <option value="audio">Audio</option>
          <option value="text">Text</option>
        </select>
      </div>

      <div className="glass-panel rounded-xl overflow-hidden">
        {loading ? (
          <div className="p-6 text-sm text-slate-400">Loading analysis history...</div>
        ) : jobs.length === 0 ? (
          <div className="p-6 text-sm text-slate-400">
            No analyses recorded yet. Run an analysis to see it here.
          </div>
        ) : (
          <div className="divide-y divide-slate-800">
            {jobs.map((job) => (
              <div
                key={job.id}
                className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
              >
                <div>
                  <div className="text-sm font-medium text-white">
                    {job.analysis_type.toUpperCase()} &mdash;{' '}
                    {job.overall_assessment || job.status}
                  </div>
                  <div className="text-xs text-slate-400 mt-0.5">
                    {new Date(job.created_at).toLocaleString()} &bull; Uncertainty:{' '}
                    {job.uncertainty_level || 'N/A'}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => handleGenerateReport(job.id)}
                    className="px-3 py-1.5 rounded-lg bg-blue-600/20 hover:bg-blue-600/30 text-blue-400 text-xs font-medium flex items-center gap-1.5"
                  >
                    <FileDown className="w-3.5 h-3.5" />
                    PDF Report
                  </button>
                  <button
                    onClick={() => handleDelete(job.id)}
                    className="p-1.5 rounded-lg text-slate-400 hover:text-rose-400 hover:bg-rose-500/10"
                    title="Delete"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
