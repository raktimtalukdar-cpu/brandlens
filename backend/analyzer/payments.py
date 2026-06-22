import re
from bs4 import BeautifulSoup


GATEWAY_SIGNATURES = {
    "razorpay": [
        r"checkout\.razorpay\.com",
        r"razorpay",
    ],
    "stripe": [
        r"js\.stripe\.com",
        r"stripe\.com/v3",
    ],
    "payu": [
        r"payumoney\.com",
        r"payu\.in",
        r"payuindia",
    ],
    "ccavenue": [
        r"ccavenue\.com",
        r"ccavenue",
    ],
    "cashfree": [
        r"cashfree\.com",
        r"cashfree",
    ],
    "instamojo": [
        r"instamojo\.com",
        r"instamojo",
    ],
    "phonepe": [
        r"phonepe\.com",
        r"phonepe",
    ],
    "paypal": [
        r"paypal\.com",
        r"paypal",
    ],
    "paytm": [
        r"securegw\.paytm\.in",
        r"paytm\.com",
    ],
    "juspay": [
        r"juspay\.in",
        r"juspay",
    ],
    "shopify_payments": [
        r"shopify-pay",
        r"shopify\.com/checkouts",
        r"cdn\.shopify\.com.*checkout",
    ],
    "woocommerce": [
        r"woocommerce",
        r"wc-ajax",
    ],
}

UPI_PATTERNS = [r"upi", r"bhim", r"gpay", r"google.pay", r"phonepe", r"paytm", r"bharat.pay"]
COD_PATTERNS = [r"cash.on.delivery", r"\bcod\b", r"pay.on.delivery"]
SUBSCRIPTION_PATTERNS = [r"subscription", r"subscribe", r"recurring", r"monthly.plan", r"yearly.plan"]
INTERNATIONAL_PATTERNS = [r"usd", r"eur", r"gbp", r"\$\s*\d", r"international.shipping", r"worldwide"]
# Matches ₹499 or Rs. 1,299 but NOT standalone "100" (discounts, percentages)
PRICE_PATTERN = re.compile(r"(?:₹|rs\.?\s*|inr\s*)\s*(\d[\d,]*)", re.I)


async def analyze_payments(html: str, url: str, is_https: bool) -> dict:
    soup = BeautifulSoup(html, "lxml")
    lower_html = html.lower()
    details = {}
    score = 0

    # HTTPS (5 pts)
    details["is_https"] = is_https
    if is_https:
        score += 5
        details["https_score"] = 5
    else:
        details["https_score"] = 0

    # Detect payment gateways (10 pts)
    detected_gateways = []
    script_tags = soup.find_all("script", src=True)
    script_srcs = " ".join(tag.get("src", "") for tag in script_tags)
    inline_scripts = " ".join(tag.get_text() for tag in soup.find_all("script"))
    form_actions = " ".join(form.get("action", "") for form in soup.find_all("form"))
    combined = f"{script_srcs} {inline_scripts} {form_actions} {lower_html}"

    for gateway, patterns in GATEWAY_SIGNATURES.items():
        for pattern in patterns:
            if re.search(pattern, combined, re.I):
                if gateway not in detected_gateways:
                    detected_gateways.append(gateway)
                break

    details["gateways_detected"] = detected_gateways
    if detected_gateways:
        score += 10
        details["gateway_score"] = 10
    else:
        details["gateway_score"] = 0

    # Multiple payment methods / UPI (5 pts)
    has_upi = any(re.search(p, lower_html) for p in UPI_PATTERNS)
    details["has_upi"] = has_upi

    payment_method_count = len(detected_gateways)
    if has_upi:
        payment_method_count += 1

    if payment_method_count >= 2 or (detected_gateways and has_upi):
        score += 5
        details["payment_methods_score"] = 5
    elif detected_gateways or has_upi:
        score += 3
        details["payment_methods_score"] = 3
    else:
        details["payment_methods_score"] = 0

    # Cart / checkout flow (5 pts)
    has_cart = bool(
        soup.find("a", href=re.compile(r"cart|checkout|basket", re.I))
        or soup.find(class_=re.compile(r"cart|checkout|basket", re.I))
        or re.search(r"add.to.cart|buy.now|checkout|add to bag", lower_html)
    )
    details["has_cart"] = has_cart
    if has_cart:
        score += 5
        details["cart_score"] = 5
    else:
        details["cart_score"] = 0

    # AOV estimation
    prices = PRICE_PATTERN.findall(lower_html)
    prices_clean = []
    for p in prices:
        try:
            prices_clean.append(int(p.replace(",", "")))
        except ValueError:
            pass
    # Filter to realistic Indian product price range (₹199–₹2,00,000)
    # Exclude typical discount % values (≤99) and suspiciously round numbers that are likely %
    prices_clean = [p for p in prices_clean if 199 <= p <= 200000]

    aov_estimate = None
    if prices_clean:
        prices_clean.sort()
        mid = len(prices_clean) // 2
        aov_estimate = prices_clean[mid]

    details["aov_estimate"] = aov_estimate
    details["price_samples"] = prices_clean[:5]

    # Extra signals
    has_cod = any(re.search(p, lower_html) for p in COD_PATTERNS)
    has_subscription = any(re.search(p, lower_html) for p in SUBSCRIPTION_PATTERNS)
    has_international = any(re.search(p, lower_html) for p in INTERNATIONAL_PATTERNS)

    details["has_cod"] = has_cod
    details["has_subscription"] = has_subscription
    details["has_international"] = has_international

    return {
        "score": min(score, 25),
        "details": details,
        "gateways": detected_gateways,
        "aov_estimate": aov_estimate,
        "has_upi": has_upi,
        "has_cod": has_cod,
        "has_subscription": has_subscription,
        "has_international": has_international,
    }
