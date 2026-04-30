import { AgentThinking } from './components/AgentThinking'
import { Portfolio } from './components/Portfolio'
import { ProactiveAdvice } from './components/ProactiveAdvice'
import { TradeFormula } from './components/TradeFormula'
import { TradeHistory } from './components/TradeHistory'
import { TradeInput } from './components/TradeInput'
import { useAgent } from './hooks/useAgent'
import { usePortfolio } from './hooks/usePortfolio'

export default function App() {
  const agent = useAgent()
  const { portfolio, history, advice, loadError, refetch } = usePortfolio()

  const handleApprove = async () => {
    await agent.approveFormula()
    await refetch()
  }

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100">
      <div className="mx-auto max-w-6xl px-6 py-8">
        <div className="mb-10">
          <h1 className="text-2xl font-bold tracking-tight text-zinc-100">
            TradeIQ
          </h1>
          <p className="mt-1 text-sm text-zinc-600">
            your personal hedge fund manager
          </p>
        </div>

        <div className="grid grid-cols-1 gap-8 lg:grid-cols-5">
          <div className="space-y-6 lg:col-span-3">
            <TradeInput
              onSubmit={agent.analyseInput}
              disabled={agent.isThinking}
            />

            {agent.isThinking && agent.thoughts && (
              <AgentThinking thoughts={agent.thoughts} />
            )}

            {agent.formula && !agent.isThinking && (
              <TradeFormula
                formula={agent.formula}
                onApprove={handleApprove}
                onReject={() => void agent.rejectFormula()}
              />
            )}

            {agent.error && (
              <div className="rounded-xl border border-red-900 bg-red-950 p-4 text-sm text-red-400">
                {agent.error}
              </div>
            )}

            {history.length > 0 && <TradeHistory history={history} />}
          </div>

          <div className="space-y-5 lg:col-span-2">
            {loadError && (
              <div className="rounded-xl border border-amber-900 bg-amber-950/40 p-3 text-sm text-amber-200">
                {loadError}
              </div>
            )}
            <Portfolio portfolio={portfolio} />
            <ProactiveAdvice advice={advice} />
          </div>
        </div>
      </div>
    </div>
  )
}
