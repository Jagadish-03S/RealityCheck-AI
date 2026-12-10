import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Image as ImageIcon,
  Video,
  Mic,
  FileText,
  Activity,
  Database,
  ArrowUpRight,
  AlertCircle,
} from 'lucide-react';

interface HealthStatus {
  status: string;
  service: string;
  version: string;
  environment: string;
  supabase_configured: boolean;
}

const quickModules = [
  {
    title: 'Image Analysis',
    desc: 'AI-generation detection, EXIF, ELA & noise analysis',
    to: '/analyze/image',
    icon: ImageIcon,
    color: 'text-blue-400 bg-blue-500/10 border-blue-500/20',
  },
  {
    title: 'Video Analysis',
    desc: 'Frame sampling, face detection & deepfake timeline',
    to: '/analyze/video',
    icon: Video,
    color: 'text-violet-400 bg-violet-500/10 border-violet-500/20',
  },
  {
    title: 'Audio Analysis',
    desc: 'Spectrograms, Librosa features & synthetic speech',
    to: '/analyze/audio',
    icon: Mic,
    color: 'text-cyan-400 bg-cyan-500/10 border-cyan-500/20',
  },
  {
    title: 'Text Verification',
    desc: 'Claim extraction, source retrieval & fact checking',
    to: '/analyze/text',
    icon: FileText,
    color: 'text-indigo-400 bg-indigo-500/10 border-indigo-500/20',
  },
];

export default function DashboardPage() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [backendError, setBackendError] = useState<string | null>(null);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  useEffect(() => {
    fetch(`${apiBase}/health`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((data: HealthStatus) => {
        setHealth(data);
        setBackendError(null);
      })
      .catch(() => {
        setBackendError('Backend API not reachable. Start FastAPI on port 8000.');
      });
  }, [apiBase]);

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-white">Forensic Operations Dashboard</h1>
        <p className="text-sm text-slate-400 mt-1">
          Select a modality to begin an authenticity investigation or review system status.
        </p>
      </div>

      {/* Live System Status */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="glass-panel rounded-xl p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-slate-400">
              Backend API
            </span>
            <Activity className="w-4 h-4 text-blue-400" />
          </div>
          <div className="mt-3">
            {health ? (
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-emerald-400" />
                <span className="text-lg font-semibold text-white">
                  Online (v{health.version})
                </span>
              </div>
            ) : (
              <div className="flex items-center gap-2 text-amber-400 text-sm">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{backendError || 'Checking...'}</span>
              </div>
            )}
          </div>
        </div>

        <div className="glass-panel rounded-xl p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-slate-400">
              Database &amp; Storage
            </span>
            <Database className="w-4 h-4 text-violet-400" />
          </div>
          <div className="mt-3">
            {health ? (
              <span className="text-lg font-semibold text-white">
                {health.supabase_configured ? 'Supabase Connected' : 'Awaiting Supabase Config'}
              </span>
            ) : (
              <span className="text-sm text-slate-400">Pending API connection</span>
            )}
          </div>
        </div>

        <div className="glass-panel rounded-xl p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium uppercase tracking-wider text-slate-400">
              Total Analyses
            </span>
          </div>
          <div className="mt-3">
            <span className="text-lg font-semibold text-white">0</span>
            <p className="text-xs text-slate-400 mt-0.5">
              Sign in and run an analysis to populate real metrics
            </p>
          </div>
        </div>
      </div>

      {/* Quick Launch Modules */}
      <div>
        <h2 className="text-lg font-semibold text-white mb-4">Analysis Modules</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {quickModules.map((mod) => {
            const Icon = mod.icon;
            return (
              <Link
                key={mod.to}
                to={mod.to}
                className="glass-panel rounded-xl p-5 hover:border-blue-500/40 transition-all group"
              >
                <div className="flex items-center justify-between mb-4">
                  <div className={`p-2.5 rounded-lg border ${mod.color}`}>
                    <Icon className="w-5 h-5" />
                  </div>
                  <ArrowUpRight className="w-4 h-4 text-slate-500 group-hover:text-blue-400 transition-colors" />
                </div>
                <h3 className="font-semibold text-white">{mod.title}</h3>
                <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">{mod.desc}</p>
              </Link>
            );
          })}
        </div>
      </div>
    </div>
  );
}
