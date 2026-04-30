import json
import re

import anthropic

from app.config import settings

WEB_SEARCH_TOOL = {
    "type": "web_search_20250305",
    "name": "web_search",
    "max_uses": 5,
}


def fetch_prices_for_symbols(symbols: list[str]) -> dict[str, float]:
    """Use Claude + web search to estimate current prices for tickers (paper trading)."""
    if not settings.anthropic_api_key:
        return {s: 100.0 for s in symbols}

    uniq = sorted({s.upper().strip() for s in symbols if s})
    if not uniq:
        return {}

    prompt = f"""Using web search, find the most recent regular-session USD stock price for each symbol.
Symbols: {", ".join(uniq)}
Respond with ONLY valid JSON: an object mapping each SYMBOL string to a positive number (price).
Example: {{"AAPL": 212.34, "MSFT": 415.2}}
No markdown, no commentary."""

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    msg = client.messages.create(
        model=settings.model,
        max_tokens=1024,
        tools=[WEB_SEARCH_TOOL],
        messages=[{"role": "user", "content": prompt}],
    )

    text_parts: list[str] = []
    for block in msg.content:
        if block.type == "text":
            text_parts.append(block.text)
    text = "\n".join(text_parts)

    try:
        start = text.find("{")
        end = text.rfind("}") + 1
        raw = json.loads(text[start:end])
        out: dict[str, float] = {}
        for k, v in raw.items():
            sym = str(k).upper()
            out[sym] = float(v)
        return out
    except (json.JSONDecodeError, TypeError, ValueError):
        nums = re.findall(r"(\b[A-Z]{1,5}\b)[^\d]{0,12}(\d+(?:\.\d+)?)", text)
        return {a: float(b) for a, b in nums if a in uniq}
