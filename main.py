# main.py
"""
Python Affirmation Generator — Animated Edition
- FastAPI backend fetching affirmations from the public API:
    https://www.affirmations.dev/
- Provides:
    - GET /           -> full page (initial server-rendered affirmation)
    - GET /fact       -> HTMX partial (HTML fragment with new affirmation)
    - GET /api/fact   -> raw JSON API (for integrations)
- Includes:
    - Small in-memory cache to avoid spamming the API
    - Graceful fallback affirmations if the external API fails
    - ID auto-generation, since affirmations.dev does not provide IDs
"""

import time
from typing import Dict, Any
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

# --- Config ---------------------------------------------------------------
AFFIRM_API_URL = "https://www.affirmations.dev/"  # public affirmation API
CACHE_TTL = 10  # seconds – how long to keep cached affirmation
# -------------------------------------------------------------------------

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# fallback affirmations (used when API fails)
FALLBACKS = [
    "You are capable of amazing things.",
    "You are enough.",
    "You can do hard things.",
    "You are growing every day.",
    "You deserve good things.",
]

# Simple in-memory cache structure
_cache: Dict[str, Any] = {
    "affirmation": None,
    "ts": 0.0
}


async def fetch_affirmation_from_api() -> Dict[str, Any]:
    """
    Fetch an affirmation from affirmations.dev.

    API returns:
        { "affirmation": "You are awesome." }

    Since the API has no ID field,
    we create a pseudo-ID using the current timestamp.

    On any error (timeout, status error, invalid JSON),
    a fallback affirmation is used.
    """
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            resp = await client.get(AFFIRM_API_URL)
            resp.raise_for_status()
            data = resp.json()

            text = data.get("affirmation", "").strip()
            if not text:
                raise ValueError("API returned empty affirmation")

            return {
                "id": int(time.time()),  # generate unique ID
                "text": text
            }

    except Exception:
        import random
        return {
            "id": 0,  # ID 0 indicates fallback / non-API source
            "text": random.choice(FALLBACKS)
        }


async def get_cached_affirmation() -> Dict[str, Any]:
    """
    Return cached affirmation if still fresh;
    otherwise fetch a new one and update cache.
    """
    now = time.time()

    if _cache["affirmation"] and (now - _cache["ts"] < CACHE_TTL):
        return _cache["affirmation"]

    affirm = await fetch_affirmation_from_api()
    _cache["affirmation"] = affirm
    _cache["ts"] = now
    return affirm


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    Render the main page with the initial affirmation.

    The affirmation is rendered server-side to ensure:
    - fast first contentful paint
    - proper SEO indexing
    """
    affirm = await get_cached_affirmation()
    return templates.TemplateResponse("index.html", {"request": request, "fact": affirm})


@app.get("/fact", response_class=HTMLResponse)
async def fact_partial(request: Request):
    """
    HTMX partial endpoint.

    Returns ONLY the animated affirmation card HTML.
    HTMX injects it dynamically into the page
    without reloading the whole document.
    """
    affirm = await get_cached_affirmation()
    return templates.TemplateResponse("fact_partial.html", {"request": request, "fact": affirm})


@app.get("/api/fact")
async def fact_json():
    """
    Raw JSON endpoint returning:
        { "id": ..., "text": "..." }

    Useful for other applications, bots, CLI tools, etc.
    """
    affirm = await get_cached_affirmation()
    return JSONResponse(affirm)
