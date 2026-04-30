import json
from datetime import datetime

import anthropic
from sqlmodel import Session, select

from app.config import settings
from app.models.pattern import UserDecision, UserPattern


def _client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=settings.anthropic_api_key)


def record_decision(
    formula_id: int,
    decision: str,
    modification: str | None,
    session: Session,
):
    d = UserDecision(
        formula_id=formula_id,
        decision=decision,
        modification=modification,
        created_at=datetime.utcnow(),
    )
    session.add(d)
    session.commit()

    decisions = session.exec(select(UserDecision)).all()
    if len(decisions) % 3 == 0:
        extract_patterns(decisions, session)


def extract_patterns(decisions: list, session: Session):
    if len(decisions) < 3 or not settings.anthropic_api_key:
        return

    history = []
    for d in decisions[-20:]:
        history.append({"decision": d.decision, "modification": d.modification})

    response = _client().messages.create(
        model=settings.model,
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": f"""Analyse these investor decisions and extract behavioural patterns.
Decisions: {json.dumps(history)}
Return a JSON array of patterns:
[
  {{
    "pattern_type": "risk_tolerance|position_size|sector_preference|confidence_threshold|timing_preference",
    "value": "description of the pattern",
    "confidence": 0.0-1.0
  }}
]
Only include patterns with confidence above 0.6. Output only JSON.""",
            }
        ],
    )

    try:
        text = _message_text(response)
        start = text.find("[")
        end = text.rfind("]") + 1
        patterns = json.loads(text[start:end])
        for p in patterns:
            existing = session.exec(
                select(UserPattern).where(UserPattern.pattern_type == p["pattern_type"])
            ).first()
            if existing:
                existing.value = p["value"]
                existing.confidence = p["confidence"]
                existing.observed_count += 1
                existing.last_updated = datetime.utcnow()
            else:
                session.add(
                    UserPattern(
                        pattern_type=p["pattern_type"],
                        value=p["value"],
                        confidence=p["confidence"],
                        observed_count=1,
                    )
                )
        session.commit()
    except (json.JSONDecodeError, KeyError, IndexError, TypeError):
        pass


def get_user_context(session: Session) -> str:
    patterns = session.exec(select(UserPattern)).all()
    if not patterns:
        return ""
    lines = ["Learned user patterns:"]
    for p in patterns:
        lines.append(
            f"- {p.pattern_type}: {p.value} (confidence: {p.confidence:.0%})"
        )
    return "\n".join(lines)


def get_proactive_advice(portfolio: dict, session: Session) -> list[str]:
    decisions = session.exec(select(UserDecision)).all()
    if len(decisions) < 5 or not settings.anthropic_api_key:
        return []

    patterns = get_user_context(session)
    response = _client().messages.create(
        model=settings.model,
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": f"""Based on this investor's patterns and current portfolio, give 1-3 short proactive observations.
Patterns: {patterns}
Portfolio: {json.dumps(portfolio)}
Return a JSON array of strings. Each string is one actionable observation.
Example: ["NVDA is up 18% — you typically take profits around 15%", "Your cash allocation is at 32% — higher than your usual 15%"]
Output only JSON array.""",
            }
        ],
    )

    try:
        text = _message_text(response)
        start = text.find("[")
        end = text.rfind("]") + 1
        return json.loads(text[start:end])
    except (json.JSONDecodeError, TypeError):
        return []


def _message_text(response) -> str:
    parts: list[str] = []
    for block in response.content:
        if block.type == "text":
            parts.append(block.text)
    return "\n".join(parts)
