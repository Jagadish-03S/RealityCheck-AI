import { useEffect, useState } from 'react';
import { Share2 } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface GraphNode {
  id: string;
  label: string;
  type: string;
}

interface GraphEdge {
  source: string;
  target: string;
  label: string;
}

export default function EvidenceGraphPage() {
  const { session } = useAuth();
  const [nodes, setNodes] = useState<GraphNode[]>([]);
  const [edges, setEdges] = useState<GraphEdge[]>([]);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  useEffect(() => {
    if (!session?.access_token) return;
    fetch(`${apiBase}/api/graph`, {
      headers: { Authorization: `Bearer ${session.access_token}` },
    })
      .then((r) => (r.ok ? r.json() : { nodes: [], edges: [] }))
      .then((d) => {
        setNodes(d.nodes || []);
        setEdges(d.edges || []);
      });
  }, [session?.access_token, apiBase]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <Share2 className="w-6 h-6 text-blue-400" />
          Interactive Evidence Graph
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Grounded relationships between your investigation cases, uploaded files, and analyses.
        </p>
      </div>

      <div className="glass-panel rounded-xl p-6 space-y-4">
        <div className="text-xs text-slate-400">
          Nodes: {nodes.length} &bull; Grounded Edges: {edges.length}
        </div>
        {nodes.length === 0 ? (
          <p className="text-sm text-slate-400">No evidence nodes recorded yet.</p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {nodes.map((n) => (
              <div
                key={n.id}
                className="p-3 rounded-lg bg-slate-900/70 border border-slate-800 text-xs"
              >
                <span className="uppercase text-blue-400 font-semibold">{n.type}</span>
                <div className="text-white font-medium mt-1 truncate">{n.label}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
