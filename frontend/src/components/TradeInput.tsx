import { ArrowRight } from 'lucide-react'
import { useState, type KeyboardEvent } from 'react'

interface Props {
  onSubmit: (input: string) => void
  disabled: boolean
}

const EXAMPLES = [
  'buy nvidia if it dips below 140',
  'protect my gains but stay in the market',
  'I think AI is overvalued, reduce my exposure',
  'go defensive — something feels off about the market',
]

export function TradeInput({ onSubmit, disabled }: Props) {
  const [value, setValue] = useState('')

  const handleSubmit = () => {
    if (value.trim() && !disabled) {
      onSubmit(value.trim())
      setValue('')
    }
  }

  const handleKey = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  return (
    <div className="space-y-4">
      <div className="relative">
        <textarea
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={handleKey}
          disabled={disabled}
          placeholder="what do you want to do with your money?"
          rows={3}
          className="w-full resize-none rounded-xl border border-zinc-700 bg-zinc-900 px-5 py-4 text-lg text-zinc-100 placeholder-zinc-600 focus:border-zinc-500 focus:outline-none disabled:opacity-40"
        />
        <button
          type="button"
          onClick={handleSubmit}
          disabled={disabled || !value.trim()}
          className="absolute bottom-4 right-4 rounded-lg bg-zinc-700 p-2 transition-colors hover:bg-zinc-600 disabled:opacity-30"
        >
          <ArrowRight size={18} className="text-zinc-200" />
        </button>
      </div>
      <div className="flex flex-wrap gap-2">
        {EXAMPLES.map((ex) => (
          <button
            key={ex}
            type="button"
            onClick={() => !disabled && onSubmit(ex)}
            disabled={disabled}
            className="rounded-full bg-zinc-800 px-3 py-1.5 text-xs text-zinc-500 transition-colors hover:bg-zinc-700 hover:text-zinc-300 disabled:opacity-30"
          >
            {ex}
          </button>
        ))}
      </div>
    </div>
  )
}
