"""
Competition Insights — powered by Azure Claude.
Identifies the brand's industry, names 3-5 nearest Indian D2C competitors,
and for each competitor surfaces 2-3 specific tactics/features to copy.
"""
import json
import httpx
from typing import Optional


async def analyze_competitor_insights(html: str, url: str, settings) -> dict:
    """
    Returns:
    {
      "industry": "...",
      "competitors": [
        {
          "name": "...",
          "url": "...",
          "why_relevant": "...",
          "copy_tactics": ["...", "..."],
          "strength": "..."   // their #1 edge
        },
        ...
      ],
      "source": "claude" | "none"
    }
    """
    if not settings.has_llm:
        return _empty()

    # Sample text from HTML (first 3000 chars after stripping tags)
    import re
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()[:3000]

    prompt = f"""You are a D2C competitive intelligence expert for the Indian market.

Analyse this website content and identify:
1. The exact industry/category (e.g. "Men's casual fashion", "Natural skincare", "Ayurvedic supplements")
2. The 4 nearest direct competitors in the INDIAN D2C market (same category, similar price point)
3. For each competitor: 2 specific UX/marketing/product tactics they do well that this brand should copy

Website URL: {url}
Website content sample:
{text}

Respond in this exact JSON format (no markdown, no code fences):
{{
  "industry": "short industry label",
  "competitors": [
    {{
      "name": "Brand Name",
      "url": "https://brandname.com",
      "strength": "one-line edge they have",
      "copy_tactics": [
        "Specific tactic 1 with concrete detail about HOW they do it",
        "Specific tactic 2 with concrete detail about HOW they do it"
      ]
    }}
  ]
}}

Rules:
- Only name real Indian D2C brands (no marketplaces like Amazon/Flipkart/Myntra)
- Tactics must be specific and actionable, not generic ("they use WhatsApp for abandoned cart recovery", not "they have good UX")
- Focus on tactics visible on their website, social, or in their checkout flow"""

    try:
        endpoint = settings.azure_anthropic_endpoint.rstrip("/")
        resp = await _call_azure(endpoint, settings, prompt)
        if resp:
            data = json.loads(resp)
            return {
                "industry": data.get("industry", ""),
                "competitors": data.get("competitors", []),
                "source": "claude",
            }
    except Exception:
        pass
    return _empty()


async def _call_azure(endpoint: str, settings, prompt: str) -> Optional[str]:
    url = f"{endpoint}/v1/messages"
    payload = {
        "model": settings.azure_deployment_name,
        "max_tokens": 1200,
        "messages": [{"role": "user", "content": prompt}],
    }
    headers = {
        "x-api-key": settings.azure_anthropic_api_key,
        "anthropic-version": "2023-06-01",
        "Content-Type": "application/json",
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(url, json=payload, headers=headers)
        if resp.status_code == 200:
            data = resp.json()
            text = data["content"][0]["text"]
            # strip any accidental code fences
            text = text.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
            return text
    return None


def _empty() -> dict:
    return {"industry": "", "competitors": [], "source": "none"}
