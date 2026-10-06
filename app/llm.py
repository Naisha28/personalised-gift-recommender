import asyncio
import json

import httpx

from . import config
from .prompt import SYSTEM, build_user_prompt
from .schemas import GiftRequest, LLMOutput


class LLMError(RuntimeError):
    pass


SCHEMA_HINT = (
    'Return ONLY a JSON object of the form {"gifts":[{"name":str,"category":str,'
    '"estimated_price_inr":int,"why_it_fits":str,"personalization_tip":str,"search_query":str}]}'
)


async def generate(req: GiftRequest) -> LLMOutput:
    """Call a hosted open-source model through an OpenAI-compatible API."""
    if not config.LLM_API_KEY:
        raise LLMError("LLM_API_KEY is not set")
    payload = {
        "model": config.MODEL,
        "temperature": 0.8,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": f"{SYSTEM}\n{SCHEMA_HINT}"},
            {"role": "user", "content": build_user_prompt(req)},
        ],
    }
    headers = {"Authorization": f"Bearer {config.LLM_API_KEY}"}
    last: Exception | None = None
    for attempt in range(3):  # retry on rate limits and malformed output
        try:
            async with httpx.AsyncClient(timeout=config.TIMEOUT_S) as c:
                resp = await c.post(f"{config.LLM_BASE_URL}/chat/completions", json=payload, headers=headers)
                if resp.status_code == 429 and attempt < 2:
                    await asyncio.sleep(min(float(resp.headers.get("retry-after", 10)), 20))
                    continue
                resp.raise_for_status()
        except httpx.HTTPStatusError as e:
            raise LLMError(f"LLM provider error {e.response.status_code}: {e.response.text[:200]}") from e
        except httpx.HTTPError as e:
            raise LLMError(f"LLM call failed: {e}") from e
        try:
            content = resp.json()["choices"][0]["message"]["content"]
            return LLMOutput.model_validate(json.loads(content))
        except Exception as e:
            last = e
    raise LLMError(f"Model returned invalid output: {last}")
