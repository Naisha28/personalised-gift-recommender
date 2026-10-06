import os

from dotenv import load_dotenv

load_dotenv()

# Any OpenAI-compatible provider serving open-source models works.
# Defaults target Groq (free tier, Llama 3.3 70B).
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
MODEL = os.getenv("GIFT_MODEL", "openai/gpt-oss-120b")
TIMEOUT_S = float(os.getenv("LLM_TIMEOUT_S", "60"))
RATE_LIMIT_MIN = os.getenv("RATE_LIMIT_MIN", "5/minute")
RATE_LIMIT_DAY = os.getenv("RATE_LIMIT_DAY", "50/day")
