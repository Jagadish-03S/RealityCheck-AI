import { Settings, LogOut } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

export default function SettingsPage() {
  const { user, signOut } = useAuth();

  return (
    <div className="glass-panel rounded-xl p-8 max-w-2xl space-y-6">
      <div className="flex items-center gap-2.5">
        <Settings className="w-6 h-6 text-blue-400" />
        <h1 className="text-2xl font-bold text-white">Account &amp; Security Settings</h1>
      </div>

      <div className="space-y-2 text-sm">
        <div className="text-slate-400">Signed in as</div>
        <div className="text-white font-medium">{user?.email || 'Not signed in'}</div>
      </div>

      {user && (
        <button
          onClick={signOut}
          className="px-4 py-2 rounded-lg bg-rose-600/20 hover:bg-rose-600/30 border border-rose-500/30 text-rose-300 text-sm font-medium flex items-center gap-2"
        >
          <LogOut className="w-4 h-4" />
          Sign Out
        </button>
      )}
    </div>
  );
}
