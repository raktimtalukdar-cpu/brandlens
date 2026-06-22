import re
import json
import httpx
from bs4 import BeautifulSoup


async def analyze_content(html: str, url: str, settings=None) -> dict:
    soup = BeautifulSoup(html, "lxml")

    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    text = soup.get_text(separator=" ", strip=True)
    text = re.sub(r"\s+", " ", text).strip()
    text_snippet = text[:4000]

    # Try Azure AI endpoint first, then direct Anthropic, then heuristic
    if settings and settings.azure_anthropic_api_key:
        result = await _score_via_azure(text_snippet, url, settings)
        if result:
            return result

    if settings and settings.anthropic_api_key:
        result = await _score_via_anthropic(text_snippet, url, settings.anthropic_api_key)
        if result:
            return result

    return _heuristic_score(soup, text)


async def _score_via_azure(text_snippet: str, url: str, settings):
    """Call Claude via Azure AI Services endpoint."""
    # Azure endpoint format: <endpoint>/v1/messages
    base = settings.azure_anthropic_endpoint.rstrip("/")
    endpoint = f"{base}/v1/messages"

    headers = {
        "x-api-key": settings.azure_anthropic_api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }

    payload = {
        "model": settings.azure_deployment_name,
        "max_tokens": 512,
        "messages": [
            {
                "role": "user",
                "content": _build_prompt(url, text_snippet),
            }
        ],
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(endpoint, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

        raw = data["content"][0]["text"].strip()
        return _parse_llm_response(raw, source="azure_claude")
    except Exception as e:
        return None


async def _score_via_anthropic(text_snippet: str, url: str, api_key: str):
    """Call Claude directly via Anthropic API."""
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=512,
            messages=[{"role": "user", "content": _build_prompt(url, text_snippet)}],
        )
        raw = message.content[0].text.strip()
        return _parse_llm_response(raw, source="claude")
    except Exception:
        return None


def _build_prompt(url: str, text_snippet: str) -> str:
    return f"""You are evaluating an Indian e-commerce website's content quality for a checkout optimisation score.

Website URL: {url}

Page text (truncated to 4000 chars):
{text_snippet}

Score each dimension and reply ONLY in this exact JSON format (no explanation outside JSON):
{{
  "readability": <0-7>,
  "product_descriptions": <0-7>,
  "policy_copy": <0-6>,
  "summary": "<one concise sentence about overall content quality>",
  "top_keywords": ["keyword1", "keyword2", "keyword3"],
  "improvement_tip": "<one specific actionable improvement for this site>"
}}

Scoring guide:
- readability (0-7): Is the content clear, well-structured, and easy to understand for Indian shoppers?
- product_descriptions (0-7): Are products described with enough detail — features, benefits, materials, sizes?
- policy_copy (0-6): Are return/refund/privacy policies clearly communicated?"""


def _parse_llm_response(raw: str, source: str):
    try:
        json_match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not json_match:
            return None
        parsed = json.loads(json_match.group())
        readability = min(int(parsed.get("readability", 5)), 7)
        product_desc = min(int(parsed.get("product_descriptions", 5)), 7)
        policy = min(int(parsed.get("policy_copy", 3)), 6)
        total = readability + product_desc + policy
        return {
            "score": min(total, 20),
            "details": {
                "readability_score": readability,
                "product_description_score": product_desc,
                "policy_score": policy,
                "summary": parsed.get("summary", ""),
                "top_keywords": parsed.get("top_keywords", []),
                "improvement_tip": parsed.get("improvement_tip", ""),
                "source": source,
            },
        }
    except Exception:
        return None


def _heuristic_score(soup, text: str) -> dict:
    score = 0
    details = {"source": "heuristic"}

    word_count = len(text.split())
    details["word_count"] = word_count

    paragraphs = soup.find_all("p")
    details["paragraph_count"] = len(paragraphs)

    if word_count >= 500 and len(paragraphs) >= 5:
        readability = 6
    elif word_count >= 200:
        readability = 4
    else:
        readability = 2
    score += readability
    details["readability_score"] = readability

    product_words = ["buy", "price", "product", "features", "description",
                     "specification", "material", "size", "colour", "color", "fabric"]
    product_hits = sum(1 for w in product_words if w in text.lower())
    product_desc = min(product_hits, 7)
    score += product_desc
    details["product_description_score"] = product_desc

    policy_words = ["return", "refund", "shipping", "privacy", "terms", "exchange", "warranty"]
    policy_hits = sum(1 for w in policy_words if w in text.lower())
    policy = min(policy_hits, 6)
    score += policy
    details["policy_score"] = policy
    details["summary"] = "Heuristic scoring — Azure AI credentials not loaded yet"
    details["top_keywords"] = []
    details["improvement_tip"] = ""

    return {"score": min(score, 20), "details": details}
