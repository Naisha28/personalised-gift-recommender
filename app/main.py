from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from . import config
from .llm import LLMError
from .schemas import GiftRequest, GiftResponse
from .service import NoGiftsError, get_recommendations


def client_ip(request: Request) -> str:
    """Real client IP behind a proxy (Render/Railway/Fly set X-Forwarded-For)."""
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


limiter = Limiter(key_func=client_ip)
app = FastAPI(title="Gift Recommender")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
STATIC = Path(__file__).parent / "static"


@app.get("/health")
def health():
    return {"ok": True, "model": config.MODEL}


@app.post("/recommend", response_model=GiftResponse)
@limiter.limit(config.RATE_LIMIT_DAY)
@limiter.limit(config.RATE_LIMIT_MIN)
async def recommend(request: Request, req: GiftRequest):
    try:
        gifts, dropped = await get_recommendations(req)
    except LLMError as e:
        raise HTTPException(502, str(e))
    except NoGiftsError as e:
        raise HTTPException(422, str(e))
    return GiftResponse(gifts=gifts, dropped=dropped, model=config.MODEL)


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
