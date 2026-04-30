import { AlertTriangle, CheckCircle, TrendingDown, TrendingUp } from 'lucide-react'
import type { TradeFormula as TF } from '../types'
import { ConfidenceBar } from './ConfidenceBar'

interface Props {
  formula: TF
  onApprove: () => void
  onReject: () => void
}

export function TradeFormula({ formula, onApprove, onReject }: Props) {
  const flags = formula.flags ?? []
  const positions = formula.positions ?? []
  const supporting = formula.signals_supporting ?? []
  const against = formula.signals_against ?? []
  const hasFlags = flags.length > 0

  return (
    <div className="space-y-5 rounded-xl border border-zinc-700 bg-zinc-900 p-6">
      <ConfidenceBar confidence={formula.confidence} />

      <p className="text-base leading-relaxed text-zinc-200">
        {formula.plain_english_summary}
      </p>

      {positions.length > 0 && (
        <div className="space-y-3">
          <p className="text-xs uppercase tracking-wider text-zinc-500">
            positions
          </p>
          {positions.map((pos, i) => (
            <div
              key={`${pos.symbol}-${i}`}
              className="flex items-start gap-3 rounded-lg bg-zinc-800 p-3"
            >
              <span
                className={`mt-0.5 rounded px-2 py-0.5 text-xs font-bold ${
                  pos.action === 'buy'
                    ? 'bg-emerald-900 text-emerald-400'
                    : 'bg-red-900 text-red-400'
                }`}
              >
                {pos.action.toUpperCase()}
              </span>
              <div className="flex-1">
                <div className="flex items-baseline gap-2">
                  <span className="font-mono font-bold text-zinc-100">
                    {pos.symbol}
                  </span>
                  <span className="text-sm text-zinc-500">
                    {pos.size_value}% of portfolio
                  </span>
                </div>
                <p className="mt-1 text-sm text-zinc-500">{pos.reasoning}</p>
                <div className="mt-2 flex gap-3 text-xs text-zinc-600">
                  <span>stop {pos.stop_loss_pct}%</span>
                  <span>target +{pos.take_profit_pct}%</span>
                  {pos.entry_condition && <span>{pos.entry_condition}</span>}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {(supporting.length > 0 || against.length > 0) && (
        <div className="space-y-2">
          <p className="text-xs uppercase tracking-wider text-zinc-500">
            signals
          </p>
          <div className="flex flex-wrap gap-2">
            {supporting.map((s, i) => (
              <span
                key={i}
                className="flex items-center gap-1 rounded-full bg-emerald-950 px-2 py-1 text-xs text-emerald-400"
              >
                <TrendingUp size={10} />
                {s}
              </span>
            ))}
            {against.map((s, i) => (
              <span
                key={i}
                className="flex items-center gap-1 rounded-full bg-amber-950 px-2 py-1 text-xs text-amber-400"
              >
                <TrendingDown size={10} />
                {s}
              </span>
            ))}
          </div>
        </div>
      )}

      {hasFlags && (
        <div className="space-y-2">
          <p className="text-xs uppercase tracking-wider text-zinc-500">flags</p>
          {flags.map((flag, i) => (
            <div
              key={i}
              className="flex items-start gap-2 rounded-lg border border-amber-900 bg-amber-950/50 p-3"
            >
              <AlertTriangle
                size={14}
                className="mt-0.5 flex-shrink-0 text-amber-500"
              />
              <p className="text-sm text-amber-300">{flag}</p>
            </div>
          ))}
        </div>
      )}

      <div className="flex gap-3 pt-2">
        <button
          type="button"
          onClick={onApprove}
          className={`flex flex-1 items-center justify-center gap-2 rounded-lg py-3 text-sm font-medium transition-colors ${
            hasFlags
              ? 'bg-amber-600 text-white hover:bg-amber-500'
              : 'bg-emerald-600 text-white hover:bg-emerald-500'
          }`}
        >
          <CheckCircle size={16} />
          {hasFlags ? 'run with caution' : 'run this strategy'}
        </button>
        <button
          type="button"
          onClick={onReject}
          className="rounded-lg bg-zinc-800 px-6 py-3 text-sm text-zinc-300 transition-colors hover:bg-zinc-700"
        >
          not quite right
        </button>
      </div>
    </div>
  )
}
