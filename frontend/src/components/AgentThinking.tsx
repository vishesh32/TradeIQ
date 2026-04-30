interface Props {
  thoughts: string
}

export function AgentThinking({ thoughts }: Props) {
  return (
    <div className="space-y-2 rounded-xl border border-zinc-800 bg-zinc-900/50 p-4">
      <div className="flex items-center gap-2">
        <div className="flex gap-1">
          {[0, 1, 2].map((i) => (
            <div
              key={i}
              className="h-1.5 w-1.5 animate-bounce rounded-full bg-emerald-500"
              style={{ animationDelay: `${i * 0.15}s` }}
            />
          ))}
        </div>
        <span className="text-xs uppercase tracking-wider text-zinc-500">
          agent thinking
        </span>
      </div>
      <pre className="max-h-40 overflow-y-auto whitespace-pre-wrap font-mono text-xs leading-relaxed text-zinc-500">
        {thoughts}
      </pre>
    </div>
  )
}
