"""
Social media scraper — extracts public profile info from Instagram, YouTube,
Twitter/X, LinkedIn to give chat experts brand context.
"""
import re
import httpx
from bs4 import BeautifulSoup
from typing import Optional


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}


async def scrape_social_profiles(handles: dict) -> dict:
    """
    handles = {
      "instagram": "bewakoof",
      "youtube": "@bewakoof",
      "twitter": "bewakoof",
      "linkedin": "bewakoof"
    }
    Returns profile summaries for each handle found.
    """
    results = {}
    tasks = []

    if handles.get("instagram"):
        handle = _clean_handle(handles["instagram"])
        tasks.append(("instagram", _scrape_instagram(handle)))
    if handles.get("youtube"):
        handle = _clean_handle(handles["youtube"])
        tasks.append(("youtube", _scrape_youtube(handle)))

    import asyncio
    fetched = await asyncio.gather(*[t[1] for t in tasks], return_exceptions=True)
    for (platform, _), result in zip(tasks, fetched):
        if isinstance(result, Exception):
            results[platform] = {"error": str(result), "platform": platform}
        elif result:
            results[platform] = result

    return results


async def _scrape_instagram(handle: str) -> Optional[dict]:
    url = f"https://www.instagram.com/{handle}/"
    try:
        async with httpx.AsyncClient(timeout=10.0, headers=HEADERS, follow_redirects=True) as client:
            resp = await client.get(url)
            html = resp.text

        # Instagram embeds JSON data in <script> tags
        followers = _extract_pattern(html, r'"edge_followed_by":\{"count":(\d+)\}')
        following = _extract_pattern(html, r'"edge_follow":\{"count":(\d+)\}')
        posts = _extract_pattern(html, r'"edge_owner_to_timeline_media":\{"count":(\d+)\}')
        bio = _extract_pattern(html, r'"biography":"([^"]*)"')
        full_name = _extract_pattern(html, r'"full_name":"([^"]*)"')
        verified = '"is_verified":true' in html

        # Fallback: og tags
        soup = BeautifulSoup(html, "lxml")
        og_desc = soup.find("meta", property="og:description")
        if og_desc and not followers:
            desc = og_desc.get("content", "")
            followers_match = re.search(r"([\d,.]+[KkMm]?)\s*Followers", desc)
            if followers_match:
                followers = followers_match.group(1)

        return {
            "platform": "instagram",
            "handle": handle,
            "url": url,
            "full_name": full_name or handle,
            "bio": bio or "",
            "followers": _format_num(followers),
            "following": _format_num(following),
            "posts": _format_num(posts),
            "verified": verified,
        }
    except Exception:
        return None


async def _scrape_youtube(handle: str) -> Optional[dict]:
    # Try @handle format first
    if not handle.startswith("@"):
        handle = f"@{handle}"
    url = f"https://www.youtube.com/{handle}"
    try:
        async with httpx.AsyncClient(timeout=10.0, headers=HEADERS, follow_redirects=True) as client:
            resp = await client.get(url)
            html = resp.text

        soup = BeautifulSoup(html, "lxml")
        subscribers = _extract_pattern(html, r'"subscriberCountText":\{"simpleText":"([^"]+)"')
        channel_name = _extract_pattern(html, r'"channelMetadataRenderer":\{"title":"([^"]+)"')
        description = _extract_pattern(html, r'"description":\{"simpleText":"([^"]{0,300})"')
        video_count = _extract_pattern(html, r'"videoCountText":\{"runs":\[\{"text":"(\d+)"')

        og_title = soup.find("meta", property="og:title")
        og_desc = soup.find("meta", property="og:description")

        return {
            "platform": "youtube",
            "handle": handle,
            "url": url,
            "channel_name": channel_name or (og_title.get("content") if og_title else handle),
            "description": description or (og_desc.get("content", "") if og_desc else ""),
            "subscribers": subscribers or "Unknown",
            "video_count": video_count or "Unknown",
        }
    except Exception:
        return None


def _clean_handle(raw: str) -> str:
    raw = raw.strip().rstrip("/")
    # Strip URL prefix if given full URL
    raw = re.sub(r"https?://(www\.)?(instagram|youtube|twitter|x|linkedin)\.com/", "", raw)
    return raw.lstrip("@").strip()


def _extract_pattern(html: str, pattern: str) -> Optional[str]:
    m = re.search(pattern, html)
    return m.group(1) if m else None


def _format_num(val) -> Optional[str]:
    if val is None:
        return None
    try:
        n = int(str(val).replace(",", ""))
        if n >= 1_000_000:
            return f"{n/1_000_000:.1f}M"
        if n >= 1_000:
            return f"{n/1_000:.1f}K"
        return str(n)
    except Exception:
        return str(val)
