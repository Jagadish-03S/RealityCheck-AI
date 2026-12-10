import { FileCheck2 } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function ReportsPage() {
  return (
    <div className="glass-panel rounded-xl p-8 max-w-2xl space-y-4">
      <div className="flex items-center gap-2.5">
        <FileCheck2 className="w-6 h-6 text-blue-400" />
        <h1 className="text-2xl font-bold text-white">Forensic Reports</h1>
      </div>
      <p className="text-sm text-slate-400 leading-relaxed">
        Generate downloadable PDF forensic reports—including SHA-256 file hashes, model versions,
        individual indicators, and explicit limitations—directly from any completed investigation in{' '}
        <Link to="/history" className="text-blue-400 hover:underline">
          Analysis History
        </Link>
        .
      </p>
    </div>
  );
}
