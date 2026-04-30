import { useEffect, useState } from 'react'
import { API_BASE } from '../apiBase'
import type { HistoryItem, Portfolio } from '../types'

function isPortfolioShape(data: unknown): data is Portfolio {
  if (!data || typeof data !== 'object') return false
  const o = data as Record<string, unknown>
  return (
    typeof o.cash === 'number' &&
    typeof o.positions_value === 'number' &&
    typeof o.total_value === 'number' &&
    Array.isArray(o.positions)
  )
}

export function usePortfolio() {
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null)
  const [history, setHistory] = useState<HistoryItem[]>([])
  const [advice, setAdvice] = useState<string[]>([])
  const [loadError, setLoadError] = useState<string | null>(null)

  const fetchPortfolio = async () => {
    try {
      const r = await fetch(`${API_BASE}/api/portfolio`)
      if (!r.ok) {
        setLoadError(`Portfolio API ${r.status}`)
        setPortfolio(null)
        return
      }
      const data: unknown = await r.json()
      if (isPortfolioShape(data)) {
        setLoadError(null)
        setPortfolio(data)
      } else {
        setLoadError('Unexpected portfolio response')
        setPortfolio(null)
      }
    } catch {
      setLoadError(
        API_BASE
          ? `Cannot reach backend at ${API_BASE}`
          : 'Cannot reach backend (start uvicorn, or set BACKEND_URL in frontend/.env if not on :8000)',
      )
      setPortfolio(null)
    }
  }

  const fetchHistory = async () => {
    try {
      const r = await fetch(`${API_BASE}/api/agent/history`)
      if (!r.ok) return
      const data = (await r.json()) as { history?: HistoryItem[] }
      setHistory(data.history || [])
    } catch {
      setHistory([])
    }
  }

  const fetchAdvice = async () => {
    try {
      const r = await fetch(`${API_BASE}/api/agent/advice`)
      if (!r.ok) return
      const data = (await r.json()) as { advice?: string[] }
      const a = data.advice
      setAdvice(Array.isArray(a) ? a : [])
    } catch {
      setAdvice([])
    }
  }

  useEffect(() => {
    void fetchPortfolio()
    void fetchHistory()
    void fetchAdvice()
    const interval = setInterval(() => {
      void fetchPortfolio()
      void fetchHistory()
    }, 30000)
    return () => clearInterval(interval)
  }, [])

  const refetch = async () => {
    await fetchPortfolio()
    await fetchHistory()
    await fetchAdvice()
  }

  return { portfolio, history, advice, loadError, refetch }
}
