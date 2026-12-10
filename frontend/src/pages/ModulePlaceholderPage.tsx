interface ModulePlaceholderProps {
  title: string;
  description: string;
}

export default function ModulePlaceholderPage({ title, description }: ModulePlaceholderProps) {
  return (
    <div className="glass-panel rounded-xl p-8 max-w-2xl">
      <h1 className="text-2xl font-bold text-white">{title}</h1>
      <p className="text-slate-400 mt-2">{description}</p>
      <div className="mt-6 inline-flex items-center px-3 py-1.5 rounded-lg bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-medium">
        Scheduled in upcoming implementation phase
      </div>
    </div>
  );
}
