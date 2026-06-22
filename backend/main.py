import asyncio
import re
import uuid
import json
from urllib.parse import urlparse
from typing import AsyncGenerator

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from config import get_settings
from models import (
    AnalyzeRequest, AnalyzeResponse, CategoryScore, SuperleapData,
    SessionStartRequest, SessionStartResponse, ChatRequest, ChatMessage,
)
from analyzer.seo import analyze_seo
from analyzer.performance import analyze_performance
from analyzer.payments import analyze_payments
from analyzer.content import analyze_content
from analyzer.trust import analyze_trust
from analyzer.llm_readability import analyze_llm_readability
from analyzer.recommendations import build_recommendations
from analyzer.superleap import lookup_merchant_products
from analyzer.social import scrape_social_profiles
from analyzer.competitor_insights import analyze_competitor_insights
from experts import EXPERT_CONFIGS, build_system_prompt

app = FastAPI(title="Website Checkout Scorer", version="3.0.0")
settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store  {session_id: {"analysis": dict, "social": dict, "brand": str}}
_sessions: dict = {}


# ── Helpers ───────────────────────────────────────────────────────────────────

def score_to_grade(score: int, max_score: int) -> str:
    pct = score / max_score * 100
    if pct >= 90: return "A"
    elif pct >= 75: return "B"
    elif pct >= 60: return "C"
    elif pct >= 40: return "D"
    return "F"


def overall_grade(score: int, max_score: int) -> str:
    pct = score / max_score * 100
    if pct >= 85: return "A"
    elif pct >= 70: return "B"
    elif pct >= 55: return "C"
    elif pct >= 35: return "D"
    return "F"


async def fetch_html(url: str):
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    async with httpx.AsyncClient(follow_redirects=True, timeout=20.0, headers=headers) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.text, str(resp.url)


def normalize_url(raw: str) -> str:
    raw = raw.strip()
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw
    return raw


async def _superleap_lookup(url: str) -> dict:
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                "http://localhost:3333/superleap/lookup",
                json={"url": url},
            )
            if resp.status_code == 200:
                return resp.json()
    except Exception:
        pass
    return {"found": False, "live_products": [], "live_product_names": [], "merchant_id": None, "account_name": None, "l30d_gmv": None}


async def _run_full_analysis(url: str) -> tuple:
    """Run all analyzers. Returns (analysis_dict, html, final_url)."""
    html, final_url = await fetch_html(url)
    is_https = final_url.startswith("https://")

    (
        seo_result,
        perf_result,
        pay_result,
        content_result,
        trust_result,
        llm_result,
        superleap_raw,
    ) = await asyncio.gather(
        analyze_seo(html, final_url),
        analyze_performance(final_url, settings.pagespeed_api_key),
        analyze_payments(html, final_url, is_https),
        analyze_content(html, final_url, settings),
        analyze_trust(html, final_url, is_https),
        analyze_llm_readability(html, final_url, settings),
        _superleap_lookup(final_url),
    )

    categories = {
        "seo": CategoryScore(score=seo_result["score"], max=20, grade=score_to_grade(seo_result["score"], 20), details=seo_result["details"]),
        "performance": CategoryScore(score=perf_result["score"], max=20, grade=score_to_grade(perf_result["score"], 20), details=perf_result["details"]),
        "checkout": CategoryScore(score=pay_result["score"], max=25, grade=score_to_grade(pay_result["score"], 25), details=pay_result["details"]),
        "content": CategoryScore(score=content_result["score"], max=20, grade=score_to_grade(content_result["score"], 20), details=content_result["details"]),
        "trust": CategoryScore(score=trust_result["score"], max=15, grade=score_to_grade(trust_result["score"], 15), details=trust_result["details"]),
        "llm": CategoryScore(score=llm_result["score"], max=20, grade=score_to_grade(llm_result["score"], 20), details=llm_result["details"]),
    }

    max_score = sum(c.max for c in categories.values())
    total = sum(c.score for c in categories.values())

    gateways = pay_result["gateways"]
    aov = pay_result.get("aov_estimate")
    traffic = trust_result.get("traffic_estimate", "unknown")
    superleap = SuperleapData(**superleap_raw) if superleap_raw else None
    competitors = pay_result.get("competitors", [])

    razorpay_recs, general_recs = build_recommendations(
        categories=categories,
        gateways=gateways,
        aov_estimate=aov,
        traffic_estimate=traffic,
        is_https=is_https,
        has_upi=pay_result.get("has_upi", False),
        has_international=pay_result.get("has_international", False),
        has_cod=pay_result.get("has_cod", False),
        has_subscription=pay_result.get("has_subscription", False),
        superleap_live_products=superleap.live_products if superleap else [],
        competitors=competitors,
    )

    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "lxml")
    title_tag = soup.find("title")
    desc_tag = soup.find("meta", attrs={"name": re.compile("description", re.I)})
    meta = {
        "title": title_tag.get_text(strip=True) if title_tag else "",
        "description": desc_tag.get("content", "") if desc_tag else "",
        "final_url": final_url,
    }

    response = AnalyzeResponse(
        url=final_url,
        overall_score=total,
        max_score=max_score,
        grade=overall_grade(total, max_score),
        categories=categories,
        payment_gateways=gateways,
        competitors=competitors,
        aov_estimate=aov,
        traffic_estimate=traffic,
        superleap=superleap,
        razorpay_recommendations=razorpay_recs,
        general_recommendations=general_recs,
        meta=meta,
    )
    return response.model_dump(), html, final_url


async def _stream_azure_claude(system: str, messages: list) -> AsyncGenerator[str, None]:
    """Stream from Azure AI Anthropic endpoint as SSE data chunks."""
    endpoint = settings.azure_anthropic_endpoint.rstrip("/")
    url = f"{endpoint}/v1/messages"

    payload = {
        "model": settings.azure_deployment_name,
        "max_tokens": 1024,
        "system": system,
        "messages": messages,
        "stream": True,
    }
    headers = {
        "x-api-key": settings.azure_anthropic_api_key,
        "anthropic-version": "2023-06-01",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        async with client.stream("POST", url, json=payload, headers=headers) as resp:
            if resp.status_code != 200:
                body = await resp.aread()
                yield f"data: {json.dumps({'error': f'Azure error {resp.status_code}: {body.decode()[:200]}'})}\n\n"
                return

            async for line in resp.aiter_lines():
                if not line or not line.startswith("data:"):
                    continue
                raw = line[5:].strip()
                if raw == "[DONE]":
                    yield "data: [DONE]\n\n"
                    break
                try:
                    evt = json.loads(raw)
                    if evt.get("type") == "content_block_delta":
                        delta = evt.get("delta", {})
                        if delta.get("type") == "text_delta":
                            text = delta.get("text", "")
                            if text:
                                yield f"data: {json.dumps({'text': text})}\n\n"
                    elif evt.get("type") == "message_stop":
                        yield "data: [DONE]\n\n"
                        break
                except (json.JSONDecodeError, KeyError):
                    continue


# ── Health ────────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "version": "3.0.0"}


# ── Legacy single-call analyze (keep for backwards compat) ────────────────────

@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest):
    url = normalize_url(req.url)
    try:
        parsed = urlparse(url)
        if not parsed.netloc:
            raise HTTPException(status_code=400, detail="Invalid URL")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid URL")

    try:
        result, _, _ = await _run_full_analysis(url)
        return result
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=422, detail=f"Could not fetch website: HTTP {e.response.status_code}")
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Could not reach website: {str(e)}")


# ── Chat Session ──────────────────────────────────────────────────────────────

@app.post("/api/session/start", response_model=SessionStartResponse)
async def session_start(req: SessionStartRequest):
    """
    Analyse the website + scrape social profiles.
    Returns a session_id that can be used for subsequent chat calls.
    """
    url = normalize_url(req.url)
    try:
        parsed = urlparse(url)
        if not parsed.netloc:
            raise HTTPException(status_code=400, detail="Invalid URL")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid URL")

    # Build social handles dict
    handles = {}
    if req.instagram:
        handles["instagram"] = req.instagram
    if req.youtube:
        handles["youtube"] = req.youtube

    # Run analysis + social scrape in parallel
    try:
        (analysis, html, final_url), social_profiles = await asyncio.gather(
            _run_full_analysis(url),
            scrape_social_profiles(handles) if handles else _empty_dict(),
        )
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=422, detail=f"Could not fetch website: HTTP {e.response.status_code}")
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Could not reach website: {str(e)}")

    # Run competitor insights in background (non-blocking — best-effort)
    competitor_insights = None
    try:
        competitor_insights = await analyze_competitor_insights(html, final_url, settings)
    except Exception:
        competitor_insights = {"industry": "", "competitors": [], "source": "none"}

    session_id = str(uuid.uuid4())
    # Use a clean brand name: prefer domain if title is too long
    raw_title = analysis.get("meta", {}).get("title", "")
    domain = (urlparse(analysis.get("url", url)).hostname or url).removeprefix("www.")
    brand = raw_title if (raw_title and len(raw_title) <= 40) else domain

    _sessions[session_id] = {
        "analysis": analysis,
        "social": social_profiles,
        "brand": brand,
        "competitor_insights": competitor_insights,
    }

    return SessionStartResponse(
        session_id=session_id,
        analysis=analysis,
        social_profiles=social_profiles,
        brand=brand,
        competitor_insights=competitor_insights,
    )


async def _empty_dict() -> dict:
    return {}


@app.post("/api/chat/stream")
async def chat_stream(req: ChatRequest):
    """
    Stream a response from the selected expert via Azure Claude SSE.
    """
    session = _sessions.get(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found. Please restart analysis.")

    if req.expert not in EXPERT_CONFIGS:
        raise HTTPException(status_code=400, detail=f"Unknown expert: {req.expert}")

    system = build_system_prompt(
        req.expert,
        session["analysis"],
        session["social"],
        session.get("competitor_insights"),
    )

    # Build message history
    messages = []
    for msg in req.history:
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": req.message})

    return StreamingResponse(
        _stream_azure_claude(system, messages),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/api/experts")
async def get_experts():
    """Return expert configurations (without system prompts) for the frontend."""
    return {k: {
        "id": v["id"],
        "name": v["name"],
        "tagline": v["tagline"],
        "avatar": v["avatar"],
        "color": v["color"],
        "bg": v["bg"],
        "border": v["border"],
        "description": v["description"],
        "suggestions": v["suggestions"],
        "welcome": v["welcome"],
    } for k, v in EXPERT_CONFIGS.items()}
