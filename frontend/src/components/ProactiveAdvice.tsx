import { Lightbulb } from 'lucide-react'

interface Props {
  advice: string[]
}

export function ProactiveAdvice({ advice }: Props) {
  if (!advice.length)
    return (
      <div className="rounded-xl border border-dashed border-zinc-800 p-4">
        <p className="text-center text-sm text-zinc-700">
          once I&apos;ve seen a few of your decisions I&apos;ll start suggesting
          things before you ask
        </p>
      </div>
    )

  return (
    <div className="space-y-2">
      <p className="text-xs uppercase tracking-wider text-zinc-500">i noticed</p>
      {advice.map((a, i) => (
        <div
          key={i}
          className="flex items-start gap-2 rounded-lg border border-zinc-800 bg-zinc-900 p-3"
        >
          <Lightbulb
            size={14}
            className="mt-0.5 flex-shrink-0 text-amber-500"
          />
          <p className="text-sm text-zinc-400">{a}</p>
        </div>
      ))}
    </div>
  )
}
