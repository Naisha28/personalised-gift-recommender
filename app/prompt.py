from .schemas import GiftRequest

SYSTEM = """You are a thoughtful gift advisor for people in India.
Rules:
- Suggest 8 specific, purchasable gifts (not vague ideas like "a nice watch" or "gift card").
- estimated_price_inr MUST be within the given budget range. Prices are in Indian Rupees.
- NEVER suggest anything related to the dislikes/avoid list.
- Match the relationship: no intimate gifts for a boss/colleague/teacher; age-appropriate always.
- Fit the occasion and Indian context (festivals, customs, brands/products available on Amazon.in or Flipkart).
- Vary categories: practical, experiential, sentimental, and one creative wildcard.
- why_it_fits must reference a specific input (interest, like, age, relation, or occasion).
- search_query is a short phrase to find the product on an Indian shopping site.
Respond with JSON only."""


def build_user_prompt(r: GiftRequest) -> str:
    def v(x):
        return x if x else "not provided"

    lines = [
        f"Recipient name: {v(r.name)}",
        f"Age: {r.age}",
        f"Gender: {v(r.gender)}",
        f"Relation to giver: {r.relation.value}",
        f"Occasion: {r.occasion.value.replace('_', ' ')}",
        f"Budget: INR {r.budget_min} to INR {r.budget_max}",
        f"Interests/hobbies: {', '.join(r.interests) or 'not provided'}",
        f"Likes: {v(r.likes)}",
        f"Dislikes / must avoid: {v(r.dislikes)}",
    ]
    if r.exclude_gifts:
        lines.append(f"Do NOT repeat these already-shown gifts: {', '.join(r.exclude_gifts)}")
    return "\n".join(lines)
