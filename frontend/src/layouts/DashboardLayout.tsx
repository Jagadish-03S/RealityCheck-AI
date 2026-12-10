import { useState } from 'react';
import { Link, Outlet, useLocation } from 'react-router-dom';
import {
  ShieldCheck,
  LayoutDashboard,
  Image as ImageIcon,
  Video,
  Mic,
  FileText,
  FileCheck2,
  History,
  Settings,
  Shield,
  Search,
  GitCompare,
  Lock,
  FolderKanban,
  Share2,
  Globe,
  Bot,
  BarChart3,
  Menu,
  X,
  LogIn,
} from 'lucide-react';

const navItems = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/analyze/image', label: 'Image Analysis', icon: ImageIcon },
  { to: '/analyze/video', label: 'Video Analysis', icon: Video },
  { to: '/analyze/audio', label: 'Audio Analysis', icon: Mic },
  { to: '/analyze/text', label: 'Text Verification', icon: FileText },
  { to: '/provenance', label: 'Provenance (C2PA)', icon: Shield },
  { to: '/source', label: 'Source Investigation', icon: Search },
  { to: '/cross-modal', label: 'Cross-Modal Sync', icon: GitCompare },
  { to: '/vault', label: 'Evidence Vault', icon: Lock },
  { to: '/cases', label: 'Cases', icon: FolderKanban },
  { to: '/graph', label: 'Evidence Graph', icon: Share2 },
  { to: '/url-scanner', label: 'URL Scanner', icon: Globe },
  { to: '/assistant', label: 'AI Assistant', icon: Bot },
  { to: '/intelligence', label: 'Threat Intel', icon: BarChart3 },
  { to: '/reports', label: 'Forensic Reports', icon: FileCheck2 },
  { to: '/history', label: 'Analysis History', icon: History },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export default function DashboardLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const location = useLocation();

  return (
    <div className="min-h-screen bg-[#060913] text-slate-100 flex">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/60 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 w-64 bg-[#0b1021] border-r border-slate-800/80 transform transition-transform duration-200 lg:static lg:translate-x-0 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex items-center justify-between h-16 px-5 border-b border-slate-800/80">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="p-1.5 rounded-lg bg-gradient-to-br from-blue-500 to-violet-600">
              <ShieldCheck className="w-5 h-5 text-white" />
            </div>
            <span className="font-semibold tracking-tight text-white">
              RealityCheck <span className="text-blue-400">AI</span>
            </span>
          </Link>
          <button
            className="lg:hidden text-slate-400 hover:text-white"
            onClick={() => setSidebarOpen(false)}
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="p-3 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = location.pathname === item.to;
            return (
              <Link
                key={item.to}
                to={item.to}
                onClick={() => setSidebarOpen(false)}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  active
                    ? 'bg-blue-500/15 text-blue-400 border border-blue-500/30'
                    : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/50'
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-slate-800/80">
          <Link
            to="/login"
            className="flex items-center justify-center gap-2 w-full px-3 py-2 rounded-lg bg-slate-800/80 hover:bg-slate-800 text-sm font-medium text-slate-200 transition-colors"
          >
            <LogIn className="w-4 h-4" />
            Sign In
          </Link>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 border-b border-slate-800/80 bg-[#080d1a]/80 backdrop-blur-md flex items-center justify-between px-4 lg:px-8 sticky top-0 z-30">
          <button
            className="lg:hidden p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
            onClick={() => setSidebarOpen(true)}
          >
            <Menu className="w-5 h-5" />
          </button>
          <div className="text-sm text-slate-400 hidden sm:block">
            Digital Media Forensics &amp; Authenticity Platform
          </div>
          <div className="flex items-center gap-3">
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              Forensic Engine Ready
            </span>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
