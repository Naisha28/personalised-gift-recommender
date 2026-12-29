from app.filters import apply_filters
from app.schemas import Gift, GiftRequest


def g(name, price, cat="x"):
    return Gift(name=name, category=cat, estimated_price_inr=price, why_it_fits="", personalization_tip="", search_query=name)


def req(**kw):
    base = dict(age=30, relation="Friend", occasion="Birthday", budget_max=2000)
    return GiftRequest(**{**base, **kw})


def test_budget_and_dislikes_and_dupes():
    gifts = [g("Coffee kit", 1500), g("Gold ring", 5000), g("Chocolate box", 500), g("Coffee kit", 1500)]
    kept, dropped = apply_filters(gifts, req(dislikes="chocolate"))
    assert [x.name for x in kept] == ["Coffee kit"]
    assert dropped == 3


def test_generic_gifts_dropped():
    kept, _ = apply_filters([g("Amazon gift card", 1000), g("Desk plant", 500)], req())
    assert [x.name for x in kept] == ["Desk plant"]
