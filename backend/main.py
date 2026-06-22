import asyncio
import re
from urllib.parse import urlparse

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from models import AnalyzeRequest, AnalyzeResponse, CategoryScore, SuperleapData
from analyzer.seo import analyze_seo
from analyzer.performance import analyze_performance
from analyzer.payments import analyze_payments
from analyzer.content import analyze_content
from analyzer.trust import analyze_trust
from analyzer.llm_readability import analyze_llm_readability
from analyzer.recommendations import build_recommendations
from analyzer.superleap import lookup_merchant_products

app = FastAPI(title="Website Checkout Scorer", version="2.0.0")
settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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


# ── Superleap MCP bridge ──────────────────────────────────────────────────────
# The Superleap MCP tool is only available inside the Claude session context.
# We expose a POST /api/superleap-lookup endpoint that the frontend can call separately,
# and also support injecting results via the request body (superleap_data).
# For server-side lookup, we call the MCP tool via the internal HTTP MCP proxy if available.

async def _superleap_lookup(url: str) -> dict:
    """
    Try to call Superleap MCP server-side via the internal proxy at localhost:3333.
    Falls back to not-found if unavailable.
    """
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


@app.get("/health")
async def health():
    return {"status": "ok", "version": "2.0.0"}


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
        html, final_url = await fetch_html(url)
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=422, detail=f"Could not fetch website: HTTP {e.response.status_code}")
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Could not reach website: {str(e)}")

    is_https = final_url.startswith("https://")

    # Run all analyzers + Superleap lookup in parallel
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

    max_score = sum(c.max for c in categories.values())  # 120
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

    return AnalyzeResponse(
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
