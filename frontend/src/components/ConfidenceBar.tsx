interface Props {
  confidence: number
}

export function ConfidenceBar({ confidence }: Props) {
  const c = Number.isFinite(confidence) ? confidence : 0
  const pct = Math.round(c * 100)
  const color =
    c >= 0.8
      ? 'bg-emerald-500'
      : c >= 0.6
        ? 'bg-amber-500'
        : 'bg-red-500'
  const label =
    c >= 0.8
      ? 'confident — signals align'
      : c >= 0.6
        ? 'reasonable — some uncertainty'
        : 'uncertain — review carefully'

  return (
    <div className="space-y-1">
      <div className="flex justify-between text-sm">
        <span className="text-zinc-400">confidence</span>
        <span className="font-mono text-zinc-200">
          {pct}% — {label}
        </span>
      </div>
      <div className="h-1.5 overflow-hidden rounded-full bg-zinc-800">
        <div
          className={`h-full rounded-full transition-all ${color}`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  )
}
