import { useEffect, useState } from 'react';
import { Lock, CheckCircle2, AlertTriangle } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface VaultFile {
  id: string;
  original_filename: string;
  media_type: string;
  sha256_hash: string;
  file_size_bytes: number;
  created_at: string;
}

export default function EvidenceVaultPage() {
  const { session } = useAuth();
  const [files, setFiles] = useState<VaultFile[]>([]);
  const [verifyMsg, setVerifyMsg] = useState<string | null>(null);
  const [verifyValid, setVerifyValid] = useState<boolean | null>(null);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  useEffect(() => {
    if (!session?.access_token) return;
    fetch(`${apiBase}/api/vault/evidence`, {
      headers: { Authorization: `Bearer ${session.access_token}` },
    })
      .then((r) => (r.ok ? r.json() : { evidence: [] }))
      .then((d) => setFiles(d.evidence || []));
  }, [session?.access_token, apiBase]);

  const handleVerify = async (fileId: string) => {
    if (!session?.access_token) return;
    const res = await fetch(`${apiBase}/api/vault/verify/${fileId}`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${session.access_token}` },
    });
    if (res.ok) {
      const data = await res.json();
      setVerifyValid(data.integrity_valid);
      setVerifyMsg(
        data.integrity_valid
          ? `Integrity verified: ${data.recomputed_sha256}`
          : `Hash mismatch detected!`
      );
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <Lock className="w-6 h-6 text-emerald-400" />
          Digital Evidence Vault
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Preserved original files with SHA-256 cryptographic hashes and integrity verification.
          Application audit logs support tracking but do not alone establish a legal chain of
          custody.
        </p>
      </div>

      {verifyMsg && (
        <div
          className={`p-3 rounded-lg text-xs flex items-center gap-2 border ${
            verifyValid
              ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-300'
              : 'bg-rose-500/10 border-rose-500/20 text-rose-300'
          }`}
        >
          {verifyValid ? (
            <CheckCircle2 className="w-4 h-4 shrink-0" />
          ) : (
            <AlertTriangle className="w-4 h-4 shrink-0" />
          )}
          <span className="break-all">{verifyMsg}</span>
        </div>
      )}

      <div className="glass-panel rounded-xl divide-y divide-slate-800">
        {files.length === 0 ? (
          <div className="p-6 text-sm text-slate-400">No evidence files stored yet.</div>
        ) : (
          files.map((f) => (
            <div key={f.id} className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="min-w-0">
                <div className="text-sm font-medium text-white truncate">{f.original_filename}</div>
                <div className="text-xs text-slate-400 font-mono truncate">SHA-256: {f.sha256_hash}</div>
              </div>
              <button
                onClick={() => handleVerify(f.id)}
                className="px-3 py-1.5 rounded-lg bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 text-xs font-medium shrink-0"
              >
                Verify Integrity
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
