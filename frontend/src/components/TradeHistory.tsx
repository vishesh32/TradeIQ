import type { HistoryItem } from '../types'

interface Props {
  history: HistoryItem[]
}

export function TradeHistory({ history }: Props) {
  if (!history.length) return null

  const statusColor: Record<string, string> = {
    complete: 'text-emerald-500',
    rejected: 'text-zinc-600',
    pending: 'text-amber-500',
    flagged: 'text-amber-500',
    executed: 'text-emerald-500',
  }

  return (
    <div className="space-y-2">
      <p className="text-xs uppercase tracking-wider text-zinc-500">
        recent strategies
      </p>
      {history.map((item) => (
        <div
          key={item.id}
          className="rounded-lg border border-zinc-800 bg-zinc-900 p-3"
        >
          <div className="flex items-start justify-between gap-2">
            <p className="text-sm italic text-zinc-400">&quot;{item.raw_input}&quot;</p>
            <span
              className={`flex-shrink-0 text-xs ${statusColor[item.status] || 'text-zinc-500'}`}
            >
              {item.status}
            </span>
          </div>
          {item.summary && (
            <p className="mt-1 line-clamp-2 text-xs text-zinc-600">
              {item.summary}
            </p>
          )}
        </div>
      ))}
    </div>
  )
}
