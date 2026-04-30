import { useCallback, useState } from 'react'
import { API_BASE } from '../apiBase'
import type { TradeFormula } from '../types'

export function useAgent() {
  const [isThinking, setIsThinking] = useState(false)
  const [thoughts, setThoughts] = useState('')
  const [formula, setFormula] = useState<TradeFormula | null>(null)
  const [formulaId, setFormulaId] = useState<number | null>(null)
  const [error, setError] = useState<string | null>(null)

  const analyseInput = useCallback(async (input: string) => {
    setIsThinking(true)
    setThoughts('')
    setFormula(null)
    setFormulaId(null)
    setError(null)

    try {
      const response = await fetch(`${API_BASE}/api/agent/analyse`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ input }),
      })

      const reader = response.body!.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const parts = buffer.split('\n\n')
        buffer = parts.pop() ?? ''

        for (const block of parts) {
          const lines = block.split('\n').filter((l) => l.startsWith('data: '))
          for (const line of lines) {
            const raw = line.replace('data: ', '').trim()
            if (raw === '[DONE]') continue

            try {
              const parsed = JSON.parse(raw) as {
                type: string
                text?: string
                data?: TradeFormula
                id?: number
              }
              if (parsed.type === 'thinking' && parsed.text != null) {
                setThoughts((prev) => prev + parsed.text)
              } else if (parsed.type === 'formula' && parsed.data) {
                setFormula(parsed.data)
              } else if (parsed.type === 'formula_id' && parsed.id != null) {
                setFormulaId(parsed.id)
              } else if (parsed.type === 'error' && parsed.text != null) {
                setError(parsed.text)
              }
            } catch {
              /* ignore partial JSON */
            }
          }
        }
      }
    } catch {
      setError('Failed to connect to TradeIQ agent')
    } finally {
      setIsThinking(false)
    }
  }, [])

  const approveFormula = useCallback(async (modification?: string) => {
    if (!formulaId) return
    await fetch(`${API_BASE}/api/agent/approve/${formulaId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ modification }),
    })
    setFormula((prev) => (prev ? { ...prev } : null))
  }, [formulaId])

  const rejectFormula = useCallback(async (reason?: string) => {
    if (!formulaId) return
    await fetch(`${API_BASE}/api/agent/reject/${formulaId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reason }),
    })
    setFormula(null)
    setThoughts('')
    setFormulaId(null)
  }, [formulaId])

  return {
    isThinking,
    thoughts,
    formula,
    formulaId,
    error,
    analyseInput,
    approveFormula,
    rejectFormula,
  }
}
