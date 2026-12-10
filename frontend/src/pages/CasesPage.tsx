import { useEffect, useState, type FormEvent } from 'react';
import { FolderKanban, Plus } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface InvestigationCase {
  id: string;
  case_number: string;
  title: string;
  status: string;
  created_at: string;
}

export default function CasesPage() {
  const { session } = useAuth();
  const [cases, setCases] = useState<InvestigationCase[]>([]);
  const [title, setTitle] = useState('');

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  const loadCases = () => {
    if (!session?.access_token) return;
    fetch(`${apiBase}/api/cases`, {
      headers: { Authorization: `Bearer ${session.access_token}` },
    })
      .then((r) => (r.ok ? r.json() : { cases: [] }))
      .then((d) => setCases(d.cases || []));
  };

  useEffect(() => {
    loadCases();
  }, [session?.access_token]);

  const handleCreate = async (e: FormEvent) => {
    e.preventDefault();
    if (!session?.access_token || !title.trim()) return;
    const res = await fetch(`${apiBase}/api/cases`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${session.access_token}`,
      },
      body: JSON.stringify({ title }),
    });
    if (res.ok) {
      setTitle('');
      loadCases();
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <FolderKanban className="w-6 h-6 text-violet-400" />
          Investigation Case Management
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Organize media, URLs, notes, and forensic reports into tracked investigation cases.
        </p>
      </div>

      <form onSubmit={handleCreate} className="glass-panel rounded-xl p-4 flex gap-3">
        <input
          type="text"
          required
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="New investigation case title..."
          className="flex-1 px-3.5 py-2 rounded-lg bg-slate-900 border border-slate-700 text-sm text-white"
        />
        <button
          type="submit"
          className="px-4 py-2 rounded-lg bg-violet-600 hover:bg-violet-500 text-white text-sm font-medium flex items-center gap-1.5"
        >
          <Plus className="w-4 h-4" />
          Create Case
        </button>
      </form>

      <div className="glass-panel rounded-xl divide-y divide-slate-800">
        {cases.length === 0 ? (
          <div className="p-6 text-sm text-slate-400">No investigation cases created yet.</div>
        ) : (
          cases.map((c) => (
            <div key={c.id} className="p-4 flex items-center justify-between">
              <div>
                <div className="text-sm font-medium text-white">
                  {c.case_number} &mdash; {c.title}
                </div>
                <div className="text-xs text-slate-400">
                  {new Date(c.created_at).toLocaleString()}
                </div>
              </div>
              <span className="px-2.5 py-1 rounded-full text-xs bg-violet-500/15 text-violet-300 border border-violet-500/30">
                {c.status}
              </span>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
