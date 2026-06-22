import time
import re
import httpx
from bs4 import BeautifulSoup
from typing import Optional


PAGESPEED_URL = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"


async def analyze_performance(url: str, api_key: str = "") -> dict:
    # Try PageSpeed API first if key is provided
    if api_key:
        result = await _try_pagespeed(url, api_key)
        if result:
            return result

    # Always run real HTTP-based analysis
    return await _real_http_analysis(url)


async def _try_pagespeed(url: str, api_key: str) -> Optional[dict]:
    params = {"url": url, "strategy": "mobile", "category": "performance", "key": api_key}
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(PAGESPEED_URL, params=params)
            resp.raise_for_status()
            data = resp.json()
        audits = data.get("lighthouseResult", {}).get("audits", {})
        perf_score_raw = data.get("lighthouseResult", {}).get("categories", {}).get("performance", {}).get("score", 0)
        lcp_val = audits.get("largest-contentful-paint", {}).get("numericValue", 99999) / 1000
        cls_val = audits.get("cumulative-layout-shift", {}).get("numericValue", 99)
        fid_val = audits.get("interactive", {}).get("numericValue", 99999) / 1000

        lcp_score = 7 if lcp_val <= 2.5 else 4 if lcp_val <= 4.0 else 2 if lcp_val <= 6.0 else 0
        cls_score = 6 if cls_val <= 0.1 else 3 if cls_val <= 0.25 else 0
        tti_score = 7 if fid_val <= 3.8 else 4 if fid_val <= 7.3 else 2 if fid_val <= 12 else 0

        return {
            "score": min(lcp_score + cls_score + tti_score, 20),
            "details": {
                "lcp_seconds": round(lcp_val, 2),
                "cls_value": round(cls_val, 3),
                "tti_seconds": round(fid_val, 2),
                "pagespeed_score": round((perf_score_raw or 0) * 100),
                "lcp_score": lcp_score, "cls_score": cls_score, "tti_score": tti_score,
                "source": "pagespeed",
            },
        }
    except Exception:
        return None


async def _real_http_analysis(url: str) -> dict:
    """
    Real performance analysis via HTTP timing + HTML page weight inspection.
    Measures: TTFB, response size, script/CSS count, image count, compression, CDN.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept-Encoding": "gzip, deflate, br",
    }

    try:
        start = time.monotonic()
        async with httpx.AsyncClient(follow_redirects=True, timeout=20.0, headers=headers) as client:
            resp = await client.get(url)
        ttfb = round(time.monotonic() - start, 3)
        html = resp.text
    except Exception as e:
        return {"score": 5, "details": {"source": "error", "error": str(e)}}

    soup = BeautifulSoup(html, "lxml")
    html_bytes = len(html.encode("utf-8"))

    # Count external scripts and stylesheets
    script_tags = [t for t in soup.find_all("script") if t.get("src")]
    css_tags = soup.find_all("link", rel=lambda r: r and "stylesheet" in r)
    img_tags = soup.find_all("img")
    lazy_imgs = [t for t in img_tags if t.get("loading") == "lazy"]

    # Check compression
    is_compressed = "gzip" in resp.headers.get("content-encoding", "") or \
                    "br" in resp.headers.get("content-encoding", "")

    # CDN detection
    cdn_headers = ["cf-ray", "x-served-by", "x-cache", "x-cdn", "via", "x-amz-cf-id", "x-fastly-request-id"]
    has_cdn = any(h in resp.headers for h in cdn_headers)
    cdn_name = _detect_cdn(resp.headers)

    # Next.js / SSR detection (proxy for fast rendering)
    is_ssr = bool(soup.find("script", id="__NEXT_DATA__") or
                  soup.find("div", id="__nuxt") or
                  "window.__INITIAL_STATE__" in html[:5000])

    details = {
        "ttfb_seconds": ttfb,
        "html_size_kb": round(html_bytes / 1024, 1),
        "external_scripts": len(script_tags),
        "stylesheets": len(css_tags),
        "total_images": len(img_tags),
        "lazy_loaded_images": len(lazy_imgs),
        "compression_enabled": is_compressed,
        "cdn_detected": has_cdn,
        "cdn_name": cdn_name,
        "is_ssr": is_ssr,
        "source": "http_analysis",
        "lcp_seconds": None,
        "cls_value": None,
        "tti_seconds": None,
    }

    score = 0

    # TTFB (7 pts) — proxy for LCP/server speed
    if ttfb <= 0.5:
        ttfb_score = 7
    elif ttfb <= 1.0:
        ttfb_score = 5
    elif ttfb <= 2.0:
        ttfb_score = 3
    elif ttfb <= 3.5:
        ttfb_score = 1
    else:
        ttfb_score = 0
    score += ttfb_score
    details["lcp_score"] = ttfb_score

    # Page weight / resource count (6 pts)
    weight_score = 0
    if html_bytes < 100_000:
        weight_score += 2
    elif html_bytes < 300_000:
        weight_score += 1

    if len(script_tags) <= 8:
        weight_score += 2
    elif len(script_tags) <= 15:
        weight_score += 1

    if len(css_tags) <= 3:
        weight_score += 2
    elif len(css_tags) <= 6:
        weight_score += 1

    score += min(weight_score, 6)
    details["cls_score"] = min(weight_score, 6)

    # Best practices (7 pts)
    best_score = 0
    if is_compressed:
        best_score += 2
    if has_cdn:
        best_score += 2
    if lazy_imgs and len(img_tags) > 0 and len(lazy_imgs) / len(img_tags) >= 0.5:
        best_score += 2
    if is_ssr:
        best_score += 1

    score += min(best_score, 7)
    details["tti_score"] = min(best_score, 7)

    return {"score": min(score, 20), "details": details}


def _detect_cdn(headers) -> str:
    h = {k.lower(): v for k, v in headers.items()}
    if "cf-ray" in h:
        return "Cloudflare"
    if "x-amz-cf-id" in h:
        return "AWS CloudFront"
    if "x-fastly-request-id" in h:
        return "Fastly"
    if "x-served-by" in h and "cache" in h.get("x-served-by", ""):
        return "Varnish/CDN"
    if "x-cache" in h:
        return "CDN (unknown)"
    return None
