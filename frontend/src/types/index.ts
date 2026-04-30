export interface TradePosition {
  symbol: string
  action: 'buy' | 'sell'
  size_type: string
  size_value: number
  entry_condition?: string
  stop_loss_pct: number
  take_profit_pct: number
  reasoning: string
}

export interface TradeFormula {
  id?: number
  intent: string
  positions: TradePosition[]
  signals_supporting: string[]
  signals_against: string[]
  confidence: number
  flags: string[]
  plain_english_summary: string
}

export interface PortfolioPosition {
  symbol: string
  quantity: number
  avg_entry_price: number
  current_price: number
  market_value: number
  unrealised_pl: number
  unrealised_pl_pct: number
}

export interface Portfolio {
  cash: number
  positions_value: number
  total_value: number
  positions: PortfolioPosition[]
}

export interface HistoryItem {
  id: number
  raw_input: string
  confidence: number
  status: string
  created_at: string
  summary: string
}
