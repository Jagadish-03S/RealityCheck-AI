import { useState, type FormEvent } from 'react';
import { Bot, Send, Loader2 } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

export default function AssistantPage() {
  const { session } = useAuth();
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  const handleAsk = async (e: FormEvent) => {
    e.preventDefault();
    if (!session?.access_token || !question.trim()) return;
    setLoading(true);
    try {
      const res = await fetch(`${apiBase}/api/assistant/ask`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${session.access_token}`,
        },
        body: JSON.stringify({ question }),
      });
      if (res.ok) {
        const data = await res.json();
        setAnswer(data.answer);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <Bot className="w-6 h-6 text-violet-400" />
          AI Investigation Assistant
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Ask questions grounded strictly in your actual forensic analysis results.
        </p>
      </div>

      <form onSubmit={handleAsk} className="glass-panel rounded-xl p-6 flex gap-3">
        <input
          type="text"
          required
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="e.g., Summarize my latest investigation and its limitations..."
          className="flex-1 px-3.5 py-2.5 rounded-lg bg-slate-900 border border-slate-700 text-sm text-white"
        />
        <button
          type="submit"
          disabled={loading}
          className="px-5 py-2.5 rounded-lg bg-violet-600 hover:bg-violet-500 disabled:opacity-50 text-white text-sm font-medium flex items-center gap-2"
        >
          {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
          Ask
        </button>
      </form>

      {answer && (
        <div className="glass-panel rounded-xl p-6 text-sm text-slate-200 leading-relaxed">
          {answer}
        </div>
      )}
    </div>
  );
}
