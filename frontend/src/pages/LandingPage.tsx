import { Link } from 'react-router-dom';
import {
  ShieldCheck,
  Image as ImageIcon,
  Video,
  Mic,
  FileText,
  ArrowRight,
  Lock,
  Scale,
  FileSearch,
} from 'lucide-react';

const capabilities = [
  {
    title: 'Image Authenticity',
    description:
      'AI-generated image classification paired with EXIF metadata extraction, Error Level Analysis (ELA), and noise consistency checks.',
    icon: ImageIcon,
    accent: 'text-blue-400 bg-blue-500/10 border-blue-500/20',
  },
  {
    title: 'Video Deepfake Analysis',
    description:
      'FFmpeg frame sampling, face detection, temporal deepfake scoring, and frame-by-frame suspicious segment timelines.',
    icon: Video,
    accent: 'text-violet-400 bg-violet-500/10 border-violet-500/20',
  },
  {
    title: 'Audio Forensics',
    description:
      'Waveform and spectrogram inspection, Librosa spectral analysis, voice activity detection, and synthetic speech classification.',
    icon: Mic,
    accent: 'text-cyan-400 bg-cyan-500/10 border-cyan-500/20',
  },
  {
    title: 'Text & Claim Verification',
    description:
      'Factual claim extraction, entity recognition, source retrieval, and contradiction analysis with transparent citations.',
    icon: FileText,
    accent: 'text-indigo-400 bg-indigo-500/10 border-indigo-500/20',
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-[#060913] text-slate-100">
      {/* Header */}
      <header className="border-b border-slate-800/80 bg-[#060913]/80 backdrop-blur-md sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="p-1.5 rounded-lg bg-gradient-to-br from-blue-500 to-violet-600">
              <ShieldCheck className="w-5 h-5 text-white" />
            </div>
            <span className="font-semibold text-lg tracking-tight">
              RealityCheck <span className="text-blue-400">AI</span>
            </span>
          </div>
          <div className="flex items-center gap-3">
            <Link
              to="/login"
              className="px-4 py-2 text-sm font-medium text-slate-300 hover:text-white transition-colors"
            >
              Sign In
            </Link>
            <Link
              to="/dashboard"
              className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-sm font-medium text-white transition-colors flex items-center gap-1.5"
            >
              Open Console
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="relative overflow-hidden py-20 lg:py-28">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-blue-900/25 via-[#060913] to-[#060913] pointer-events-none" />
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 relative text-center">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-medium mb-6">
            Multimodal Digital Media Forensics
          </div>
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight text-white leading-tight">
            Evidence-Based{' '}
            <span className="bg-gradient-to-r from-blue-400 to-violet-400 bg-clip-text text-transparent">
              Media Authenticity
            </span>{' '}
            Analysis
          </h1>
          <p className="mt-6 text-lg text-slate-400 max-w-2xl mx-auto leading-relaxed">
            Investigate images, videos, audio recordings, and text claims for indicators of AI
            generation, manipulation, and synthetic media—with transparent confidence levels and
            documented model limitations.
          </p>
          <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
            <Link
              to="/dashboard"
              className="px-6 py-3 rounded-lg bg-gradient-to-r from-blue-600 to-violet-600 hover:from-blue-500 hover:to-violet-500 text-white font-medium transition-all flex items-center gap-2 shadow-lg shadow-blue-500/20"
            >
              Launch Forensic Console
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/register"
              className="px-6 py-3 rounded-lg bg-slate-800/80 hover:bg-slate-800 border border-slate-700 text-slate-200 font-medium transition-colors"
            >
              Create Analyst Account
            </Link>
          </div>
        </div>
      </section>

      {/* Capabilities */}
      <section className="py-16 border-t border-slate-800/60">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-2xl sm:text-3xl font-bold text-white">
              Multimodal Forensic Pipeline
            </h2>
            <p className="mt-2 text-slate-400">
              Specialized analyzers for each media type, unified by an evidence-first reporting engine.
            </p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {capabilities.map((cap) => {
              const Icon = cap.icon;
              return (
                <div
                  key={cap.title}
                  className="glass-panel rounded-xl p-6 hover:border-slate-700 transition-colors"
                >
                  <div className={`w-10 h-10 rounded-lg border flex items-center justify-center mb-4 ${cap.accent}`}>
                    <Icon className="w-5 h-5" />
                  </div>
                  <h3 className="text-lg font-semibold text-white mb-2">{cap.title}</h3>
                  <p className="text-sm text-slate-400 leading-relaxed">{cap.description}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Principles */}
      <section className="py-16 border-t border-slate-800/60 bg-[#080d1a]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="flex gap-4">
            <Scale className="w-6 h-6 text-blue-400 shrink-0 mt-1" />
            <div>
              <h3 className="font-semibold text-white">No Binary Guesswork</h3>
              <p className="mt-1 text-sm text-slate-400">
                Outputs calibrated forensic indicators and uncertainty levels rather than claiming
                definitive proof from a single score.
              </p>
            </div>
          </div>
          <div className="flex gap-4">
            <FileSearch className="w-6 h-6 text-violet-400 shrink-0 mt-1" />
            <div>
              <h3 className="font-semibold text-white">Explainable Evidence</h3>
              <p className="mt-1 text-sm text-slate-400">
                Every report includes SHA-256 hashes, model versions, visual heatmaps or timelines,
                and explicit technique limitations.
              </p>
            </div>
          </div>
          <div className="flex gap-4">
            <Lock className="w-6 h-6 text-emerald-400 shrink-0 mt-1" />
            <div>
              <h3 className="font-semibold text-white">Isolated &amp; Private</h3>
              <p className="mt-1 text-sm text-slate-400">
                Uploaded media is validated, processed in isolation, and scoped strictly to your
                authenticated account.
              </p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
