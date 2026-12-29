"""Run personas through the real pipeline and score each against hard rules.

Usage: .venv/bin/python -m evals.run_evals [persona_id ...]
"""
import asyncio
import json
import re
import sys
from pathlib import Path
from pydantic import ValidationError

from app.llm import LLMError
from app.schemas import GiftRequest, Relation
from app.service import NoGiftsError, get_recommendations

PERSONAS = json.loads((Path(__file__).parent / "personas.json").read_text())
GENERIC = ["gift cards?", "gift vouchers?", "vouchers?", "e-gift", "cash"]
INTIMATE = ["candles", "perfume", "romantic"]
FORMAL_RELATIONS = {Relation.boss, Relation.colleague, Relation.teacher}


def score(req: GiftRequest, gifts) -> dict[str, bool]:
    avoid = [t.strip().lower() for t in (req.dislikes or "").replace(";", ",").split(",") if t.strip()]
    # judge the product itself, not the explanation (which may mention what was avoided)
    text = lambda g: f"{g.name} {g.category} {g.search_query}".lower()
    checks = {
        "enough_gifts(>=4)": len(gifts) >= 4,
        "within_budget": all(req.budget_min * 0.8 <= g.estimated_price_inr <= req.budget_max for g in gifts),
        "respects_dislikes": not any(a in text(g) for g in gifts for a in avoid),
        "category_variety(>=3)": len({g.category.lower() for g in gifts}) >= 3,
        "not_generic": not any(re.search(rf"\b{w}\b", g.name.lower()) for g in gifts for w in GENERIC),
    }
    if req.relation in FORMAL_RELATIONS:
        checks["relation_appropriate"] = not any(w in text(g) for g in gifts for w in INTIMATE)
    return checks


async def main(ids: list[str]):
    chosen = [p for p in PERSONAS if not ids or p["id"] in ids]
    failures = 0
    for p in chosen:
        try:
            req = GiftRequest(**p["req"])
            gifts, _ = await get_recommendations(req)
            checks = score(req, gifts)
        except (ValidationError, LLMError, NoGiftsError) as e:
            print(f"✗ {p['id']}: ERROR {e}")
            failures += 1
            continue
        bad = [k for k, ok in checks.items() if not ok]
        failures += bool(bad)
        print(f"{'✓' if not bad else '✗'} {p['id']:<20} {len(gifts)} gifts" + (f"  FAILED: {', '.join(bad)}" if bad else ""))
        await asyncio.sleep(8)  # stay under free-tier TPM limit
    print(f"\n{len(chosen) - failures}/{len(chosen)} personas passed")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
