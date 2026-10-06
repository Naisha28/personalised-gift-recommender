from .filters import apply_filters
from .llm import generate
from .schemas import Gift, GiftRequest

MAX_ATTEMPTS = 2
MIN_GIFTS = 4


class NoGiftsError(RuntimeError):
    pass


async def get_recommendations(req: GiftRequest) -> tuple[list[Gift], int]:
    """LLM call + code-side filtering, retrying once if too few gifts survive."""
    kept: list[Gift] = []
    dropped = 0
    for _ in range(MAX_ATTEMPTS):
        out = await generate(req)
        batch, d = apply_filters(out.gifts, req)
        kept, dropped = kept + batch, dropped + d
        if len(kept) >= MIN_GIFTS:
            break
        req = req.model_copy(update={"exclude_gifts": req.exclude_gifts + [g.name for g in kept]})
    if not kept:
        raise NoGiftsError("No suitable gifts found; try widening the budget.")
    return kept, dropped
