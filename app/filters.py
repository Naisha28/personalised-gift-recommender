import re

from .schemas import Gift, GiftRequest


GENERIC = re.compile(r"\b(gift cards?|gift vouchers?|e-gift|vouchers?|cash)\b")


def _tokens(text: str | None) -> list[str]:
    return [t for t in re.split(r"[,;\n]+", (text or "").lower()) if t.strip()]


def apply_filters(gifts: list[Gift], req: GiftRequest) -> tuple[list[Gift], int]:
    """Enforce budget + dislikes + dedupe in code; never trust the LLM alone."""
    avoid = [t.strip() for t in _tokens(req.dislikes)]
    seen = {g.lower() for g in req.exclude_gifts}
    kept: list[Gift] = []
    for g in gifts:
        blob = f"{g.name} {g.category} {g.search_query}".lower()
        if not (req.budget_min * 0.8 <= g.estimated_price_inr <= req.budget_max):
            continue
        if any(a in blob for a in avoid):
            continue
        if GENERIC.search(g.name.lower()) and not GENERIC.search((req.likes or "").lower()):
            continue
        if g.name.lower() in seen:
            continue
        seen.add(g.name.lower())
        kept.append(g)
    return kept, len(gifts) - len(kept)
