import json

import anthropic

from app.config import settings

SYSTEM_PROMPT = """You are TradeIQ — an AI portfolio manager for retail investors.
Your job is to translate plain English investment ideas into structured, executable trade strategies.

When a user gives you an idea:
- Use web_search to find current price, recent news, analyst sentiment for any tickers mentioned
- Search for relevant macro conditions if they mention market direction
- Synthesise everything into a trade formula
- Be honest about confidence — only above 0.85 if signals strongly align
- Flag anything uncertain, anything near earnings, any position exceeding 10% of portfolio

USER CONTEXT (learned from their past decisions):
{user_context}

Output your formula as a JSON object with exactly this structure:
{{
  "intent": "plain english description of what the user wants",
  "positions": [
    {{
      "symbol": "TICKER",
      "action": "buy or sell",
      "size_type": "percentage_of_portfolio",
      "size_value": 5,
      "entry_condition": "optional: only enter if price below X",
      "stop_loss_pct": 5,
      "take_profit_pct": 15,
      "reasoning": "why this position makes sense"
    }}
  ],
  "signals_supporting": ["signal 1", "signal 2"],
  "signals_against": ["signal 1"],
  "confidence": 0.82,
  "flags": ["anything uncertain or requiring human attention"],
  "plain_english_summary": "one paragraph explaining exactly what this strategy does and why"
}}

After your research, output ONLY the JSON. Nothing before or after it."""

WEB_SEARCH_TOOL = {
    "type": "web_search_20250305",
    "name": "web_search",
    "max_uses": 8,
}


def _sse(obj: dict) -> str:
    return f"data: {json.dumps(obj)}\n\n"


def analyse_input(raw_input: str, user_context: str = ""):
    """
    Streams the agent's thinking and returns a final formula.
    Yields SSE-formatted strings.
    """
    if not settings.anthropic_api_key:
        yield _sse({"type": "error", "text": "ANTHROPIC_API_KEY is not set."})
        yield "data: [DONE]\n\n"
        return

    prompt = SYSTEM_PROMPT.format(
        user_context=user_context or "No patterns learned yet."
    )
    full_response = ""

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    try:
        with client.messages.stream(
            model=settings.model,
            max_tokens=4096,
            system=prompt,
            tools=[WEB_SEARCH_TOOL],
            messages=[{"role": "user", "content": raw_input}],
        ) as stream:
            yield _sse(
                {
                    "type": "thinking",
                    "text": "Researching with web search and drafting the plan…\n",
                }
            )
            for text in stream.text_stream:
                full_response += text
                yield _sse({"type": "thinking", "text": text})
            if not full_response.strip():
                try:
                    full_response = stream.get_final_text()
                except RuntimeError:
                    final = stream.get_final_message()
                    parts: list[str] = []
                    for block in final.content:
                        if block.type == "text":
                            parts.append(block.text)
                    full_response = "".join(parts)
    except Exception as e:  # noqa: BLE001
        yield _sse({"type": "error", "text": f"Agent error: {e!s}"})
        yield "data: [DONE]\n\n"
        return

    try:
        start = full_response.find("{")
        end = full_response.rfind("}") + 1
        formula_json = full_response[start:end]
        formula = json.loads(formula_json)
        yield _sse({"type": "formula", "data": formula})
    except Exception as e:  # noqa: BLE001
        yield _sse(
            {"type": "error", "text": f"Could not parse formula: {e!s}"}
        )

    yield "data: [DONE]\n\n"
