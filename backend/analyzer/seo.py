import re
from bs4 import BeautifulSoup


async def analyze_seo(html: str, url: str) -> dict:
    soup = BeautifulSoup(html, "lxml")
    details = {}
    score = 0

    # Title tag (5 pts)
    title = soup.find("title")
    if title:
        title_text = title.get_text(strip=True)
        details["title"] = title_text
        title_len = len(title_text)
        if 10 <= title_len <= 70:
            score += 5
            details["title_score"] = 5
        elif title_len > 0:
            score += 3
            details["title_score"] = 3
        else:
            details["title_score"] = 0
    else:
        details["title"] = None
        details["title_score"] = 0

    # Meta description (5 pts)
    meta_desc = soup.find("meta", attrs={"name": re.compile("description", re.I)})
    if meta_desc:
        desc_content = meta_desc.get("content", "")
        details["meta_description"] = desc_content
        desc_len = len(desc_content)
        if 50 <= desc_len <= 160:
            score += 5
            details["meta_description_score"] = 5
        elif desc_len > 0:
            score += 3
            details["meta_description_score"] = 3
        else:
            details["meta_description_score"] = 0
    else:
        details["meta_description"] = None
        details["meta_description_score"] = 0

    # H1 + H2 structure (4 pts)
    h1s = soup.find_all("h1")
    h2s = soup.find_all("h2")
    details["h1_count"] = len(h1s)
    details["h2_count"] = len(h2s)
    heading_score = 0
    if len(h1s) == 1:
        heading_score += 2
    elif len(h1s) > 1:
        heading_score += 1
    if len(h2s) >= 2:
        heading_score += 2
    elif len(h2s) == 1:
        heading_score += 1
    score += heading_score
    details["heading_score"] = heading_score

    # Image alt tags (3 pts)
    imgs = soup.find_all("img")
    total_imgs = len(imgs)
    imgs_with_alt = sum(1 for img in imgs if img.get("alt", "").strip())
    details["total_images"] = total_imgs
    details["images_with_alt"] = imgs_with_alt
    if total_imgs == 0:
        img_score = 2
    elif imgs_with_alt / total_imgs >= 0.8:
        img_score = 3
    elif imgs_with_alt / total_imgs >= 0.5:
        img_score = 2
    else:
        img_score = 0
    score += img_score
    details["image_alt_score"] = img_score

    # Schema / JSON-LD structured data (3 pts)
    schema_tags = soup.find_all("script", {"type": "application/ld+json"})
    og_tags = soup.find_all("meta", property=re.compile("^og:"))
    details["schema_count"] = len(schema_tags)
    details["og_tags"] = len(og_tags)
    if schema_tags:
        score += 3
        details["schema_score"] = 3
    elif og_tags:
        score += 2
        details["schema_score"] = 2
    else:
        details["schema_score"] = 0

    return {"score": min(score, 20), "details": details}
