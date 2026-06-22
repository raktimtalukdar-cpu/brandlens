"""
LLM Readability Score — measures how well an AI search engine (Perplexity, ChatGPT Search,
Google AI Overviews) can understand and surface this website's content.
Scored by Claude via Azure AI, with heuristic fallback.
"""
import re
import json
import httpx
from bs4 import BeautifulSoup


async def analyze_llm_readability(html: str, url: str, settings=None) -> dict:
    soup = BeautifulSoup(html, "lxml")

    # Heuristic signals (always computed)
    heuristic = _heuristic_signals(soup, html)

    # Try Claude scoring on top
    if settings and settings.azure_anthropic_api_key:
        result = await _score_via_azure(soup, html, url, heuristic, settings)
        if result:
            return result

    return _heuristic_score(heuristic)


def _heuristic_signals(soup, html: str) -> dict:
    lower = html.lower()

    # JSON-LD structured data
    schema_tags = soup.find_all("script", {"type": "application/ld+json"})
    schema_types = []
    for tag in schema_tags:
        try:
            data = json.loads(tag.string or "")
            t = data.get("@type", "")
            if isinstance(t, list):
                schema_types.extend(t)
            elif t:
                schema_types.append(t)
        except Exception:
            pass

    # FAQ detection
    has_faq = bool(
        re.search(r"faq|frequently.asked|common.question", lower)
        or any(t == "FAQPage" for t in schema_types)
    )

    # Product schema
    has_product_schema = any(t in ("Product", "ItemList", "Offer") for t in schema_types)

    # Organization / brand schema
    has_org_schema = any(t in ("Organization", "LocalBusiness", "Brand", "Store") for t in schema_types)

    # Breadcrumbs
    has_breadcrumbs = bool(
        soup.find(class_=re.compile(r"breadcrumb", re.I))
        or any(t == "BreadcrumbList" for t in schema_types)
    )

    # Content-to-HTML ratio (how much is actual text vs markup)
    for tag in BeautifulSoup(html, "lxml")(["script", "style"]):
        tag.decompose()
    text = BeautifulSoup(html, "lxml").get_text(separator=" ", strip=True)
    text = re.sub(r"\s+", " ", text).strip()
    content_ratio = len(text) / max(len(html), 1)

    # Semantic HTML: article, main, section tags
    has_semantic = bool(
        soup.find("article") or soup.find("main") or soup.find("section")
    )

    # Heading hierarchy
    h1s = soup.find_all("h1")
    h2s = soup.find_all("h2")
    h3s = soup.find_all("h3")

    # Open Graph completeness
    og_title = soup.find("meta", property="og:title")
    og_desc = soup.find("meta", property="og:description")
    og_image = soup.find("meta", property="og:image")
    og_score = sum([bool(og_title), bool(og_desc), bool(og_image)])

    # Internal links (site structure clarity)
    all_links = soup.find_all("a", href=True)
    internal_links = [a for a in all_links if not a["href"].startswith("http")]

    return {
        "schema_types": schema_types,
        "has_product_schema": has_product_schema,
        "has_org_schema": has_org_schema,
        "has_faq": has_faq,
        "has_breadcrumbs": has_breadcrumbs,
        "content_ratio": round(content_ratio, 3),
        "has_semantic_html": has_semantic,
        "h1_count": len(h1s),
        "h2_count": len(h2s),
        "h3_count": len(h3s),
        "og_completeness": og_score,
        "internal_link_count": len(internal_links),
        "text_length": len(text),
        "text_snippet": text[:3000],
    }


async def _score_via_azure(soup, html, url, signals, settings) -> dict:
    base = settings.azure_anthropic_endpoint.rstrip("/")
    endpoint = f"{base}/v1/messages"
    headers = {
        "x-api-key": settings.azure_anthropic_api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }

    prompt = f"""You are evaluating an Indian e-commerce website for LLM/AI search engine discoverability.
AI search engines like Perplexity, ChatGPT Search, and Google AI Overviews crawl and summarize websites.
A high LLM score means the site's content can be accurately understood and summarized by an AI.

Website: {url}
Schema types found: {signals['schema_types']}
Has FAQ section: {signals['has_faq']}
Has product schema: {signals['has_product_schema']}
Has org/brand schema: {signals['has_org_schema']}
Content-to-HTML ratio: {signals['content_ratio']} (higher = more content, less markup bloat)
Has semantic HTML (article/main/section): {signals['has_semantic_html']}
Open Graph completeness: {signals['og_completeness']}/3

Page text sample:
{signals['text_snippet'][:2500]}

Score each dimension and reply ONLY in this exact JSON format:
{{
  "entity_clarity": <0-5>,
  "content_structure": <0-5>,
  "factual_density": <0-5>,
  "schema_coverage": <0-5>,
  "ai_summary": "<what an AI would say about this brand in one sentence>",
  "llm_gap": "<biggest reason an LLM would struggle to surface this site accurately>"
}}

Scoring guide:
- entity_clarity (0-5): Can an LLM clearly identify what brand this is, what they sell, and their USP?
- content_structure (0-5): Are headings, lists, and sections used clearly to organize information?
- factual_density (0-5): Does the page contain specific, factual product/brand information (not just marketing fluff)?
- schema_coverage (0-5): Does the site use structured data (schema.org) that helps LLMs understand entities?"""

    payload = {
        "model": settings.azure_deployment_name,
        "max_tokens": 400,
        "messages": [{"role": "user", "content": prompt}],
    }

    try:
        async with httpx.AsyncClient(timeout=25.0) as client:
            resp = await client.post(endpoint, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
        raw = data["content"][0]["text"].strip()
        json_match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not json_match:
            return None
        parsed = json.loads(json_match.group())

        entity = min(int(parsed.get("entity_clarity", 3)), 5)
        structure = min(int(parsed.get("content_structure", 3)), 5)
        factual = min(int(parsed.get("factual_density", 3)), 5)
        schema = min(int(parsed.get("schema_coverage", 3)), 5)
        total = entity + structure + factual + schema

        return {
            "score": min(total, 20),
            "details": {
                **signals,
                "entity_clarity_score": entity,
                "content_structure_score": structure,
                "factual_density_score": factual,
                "schema_coverage_score": schema,
                "ai_summary": parsed.get("ai_summary", ""),
                "llm_gap": parsed.get("llm_gap", ""),
                "source": "azure_claude",
            },
        }
    except Exception:
        return None


def _heuristic_score(signals: dict) -> dict:
    score = 0

    # Schema coverage (0-5)
    schema_score = min(len(signals["schema_types"]), 3)
    if signals["has_product_schema"]:
        schema_score += 1
    if signals["has_org_schema"]:
        schema_score += 1
    schema_score = min(schema_score, 5)
    score += schema_score

    # Content structure (0-5)
    struct_score = 0
    if signals["h1_count"] == 1:
        struct_score += 1
    if signals["h2_count"] >= 2:
        struct_score += 1
    if signals["has_semantic_html"]:
        struct_score += 1
    if signals["has_breadcrumbs"]:
        struct_score += 1
    if signals["has_faq"]:
        struct_score += 1
    score += min(struct_score, 5)

    # Factual density proxy — content ratio + text length
    if signals["content_ratio"] >= 0.2 and signals["text_length"] >= 500:
        score += 4
    elif signals["text_length"] >= 200:
        score += 2
    else:
        score += 1

    # OG completeness
    score += min(signals["og_completeness"], 3) - (3 - signals["og_completeness"])
    score = max(score, 0)

    return {
        "score": min(score, 20),
        "details": {
            **signals,
            "entity_clarity_score": None,
            "content_structure_score": None,
            "factual_density_score": None,
            "schema_coverage_score": None,
            "ai_summary": "",
            "llm_gap": "",
            "source": "heuristic",
        },
    }
