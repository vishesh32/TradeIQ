import type { Portfolio as P } from '../types'

interface Props {
  portfolio: P | null
}

export function Portfolio({ portfolio }: Props) {
  if (!portfolio)
    return (
      <div className="animate-pulse rounded-xl border border-zinc-800 p-5">
        <div className="mb-4 h-4 w-1/3 rounded bg-zinc-800" />
        <div className="h-8 w-1/2 rounded bg-zinc-800" />
      </div>
    )

  const positions = portfolio.positions ?? []

  return (
    <div className="space-y-4 rounded-xl border border-zinc-800 p-5">
      <div>
        <p className="mb-1 text-xs uppercase tracking-wider text-zinc-500">
          portfolio value
        </p>
        <p className="font-mono text-3xl text-zinc-100">
          $
          {(portfolio.total_value ?? 0).toLocaleString('en-US', {
            minimumFractionDigits: 2,
          })}
        </p>
        <p className="mt-1 text-sm text-zinc-500">
          $
          {(portfolio.cash ?? 0).toLocaleString('en-US', {
            minimumFractionDigits: 2,
          })}{' '}
          cash
        </p>
      </div>

      {positions.length > 0 && (
        <div className="space-y-2">
          {positions.map((pos, i) => (
            <div key={i} className="flex items-center justify-between">
              <div>
                <span className="font-mono text-sm text-zinc-300">
                  {pos.symbol}
                </span>
                <span className="ml-2 text-xs text-zinc-600">
                  {pos.quantity} shares
                </span>
              </div>
              <div className="text-right">
                <p className="font-mono text-sm text-zinc-300">
                  ${(pos.market_value ?? 0).toLocaleString()}
                </p>
                <p
                  className={`font-mono text-xs ${(pos.unrealised_pl_pct ?? 0) >= 0 ? 'text-emerald-500' : 'text-red-500'}`}
                >
                  {(pos.unrealised_pl_pct ?? 0) >= 0 ? '+' : ''}
                  {(pos.unrealised_pl_pct ?? 0).toFixed(2)}%
                </p>
              </div>
            </div>
          ))}
        </div>
      )}

      {positions.length === 0 && (
        <p className="text-sm text-zinc-600">no open positions</p>
      )}
    </div>
  )
}
