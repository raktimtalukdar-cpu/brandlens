import re
from bs4 import BeautifulSoup


async def analyze_trust(html: str, url: str, is_https: bool) -> dict:
    soup = BeautifulSoup(html, "lxml")
    lower_html = html.lower()
    details = {}
    score = 0

    # SSL / HTTPS (3 pts) — already computed in payments, duplicate for standalone use
    details["is_https"] = is_https
    if is_https:
        score += 3
        details["https_score"] = 3
    else:
        details["https_score"] = 0

    # Privacy policy (3 pts)
    privacy_link = bool(
        soup.find("a", href=re.compile(r"privacy", re.I))
        or soup.find("a", string=re.compile(r"privacy.policy", re.I))
        or re.search(r"privacy.policy|data.protection", lower_html)
    )
    details["has_privacy_policy"] = privacy_link
    if privacy_link:
        score += 3
        details["privacy_score"] = 3
    else:
        details["privacy_score"] = 0

    # Return / refund policy (3 pts)
    return_link = bool(
        soup.find("a", href=re.compile(r"return|refund|exchange", re.I))
        or soup.find("a", string=re.compile(r"return|refund|exchange", re.I))
        or re.search(r"return.policy|refund.policy|easy.returns?|free.returns?", lower_html)
    )
    details["has_return_policy"] = return_link
    if return_link:
        score += 3
        details["return_policy_score"] = 3
    else:
        details["return_policy_score"] = 0

    # Contact info (3 pts)
    has_phone = bool(re.search(r"(?:\+91|0)?[6-9]\d{9}", lower_html))
    has_email = bool(re.search(r"[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}", lower_html))
    has_contact_page = bool(
        soup.find("a", href=re.compile(r"contact", re.I))
        or re.search(r"contact.us", lower_html)
    )
    details["has_phone"] = has_phone
    details["has_email"] = has_email
    details["has_contact_page"] = has_contact_page
    contact_score = min((has_phone + has_email + has_contact_page) * 1, 3)
    score += contact_score
    details["contact_score"] = contact_score

    # Social proof: reviews, ratings, testimonials (3 pts)
    has_reviews = bool(re.search(r"review|rating|testimonial|customer.say|star|verified.buyer", lower_html))
    trust_badges = bool(re.search(r"secure.payment|trust.badge|100%.genuine|original|certified|guaranteed", lower_html))
    social_media = bool(
        soup.find("a", href=re.compile(r"instagram|facebook|twitter|youtube", re.I))
    )
    details["has_reviews"] = has_reviews
    details["has_trust_badges"] = trust_badges
    details["has_social_media"] = social_media
    social_score = min((has_reviews + trust_badges + social_media), 3)
    score += social_score
    details["social_proof_score"] = social_score

    # Traffic estimate heuristic
    has_analytics = bool(
        re.search(r"google-analytics|gtag\(|_ga|googletagmanager|mixpanel|hotjar|clarity", lower_html)
    )
    details["has_analytics"] = has_analytics
    seo_quality = (
        bool(soup.find("title"))
        and bool(soup.find("meta", attrs={"name": re.compile("description", re.I)}))
    )

    if has_analytics and seo_quality and score >= 10:
        traffic_estimate = "medium"
    elif has_analytics or seo_quality:
        traffic_estimate = "low-medium"
    else:
        traffic_estimate = "low"

    details["traffic_estimate"] = traffic_estimate

    return {
        "score": min(score, 15),
        "details": details,
        "traffic_estimate": traffic_estimate,
    }
