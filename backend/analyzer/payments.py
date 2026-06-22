import re
from bs4 import BeautifulSoup


# ── Payment gateway fingerprints ──────────────────────────────────────────────
GATEWAY_SIGNATURES = {
    "razorpay":         [r"checkout\.razorpay\.com", r"razorpay\.com/v1", r"\"razorpay\""],
    "stripe":           [r"js\.stripe\.com", r"stripe\.com/v3"],
    "payu":             [r"payumoney\.com", r"payu\.in", r"secure\.payu\.in", r"payuindia"],
    "ccavenue":         [r"ccavenue\.com"],
    "cashfree":         [r"cashfree\.com", r"cashfreeapps", r"cfwapi"],
    "instamojo":        [r"instamojo\.com"],
    "phonepe":          [r"phonepe\.com/v1", r"phonepe-pg"],
    "paypal":           [r"paypal\.com/sdk", r"paypalobjects\.com"],
    "paytm":            [r"securegw\.paytm\.in", r"pgbankpgw\.paytm\.in"],
    "juspay":           [r"juspay\.in", r"hypercheckout\.juspay"],
    "shopify_payments": [r"shopify\.com/checkouts", r"cdn\.shopify\.com.*checkout"],
}

# ── Competitor-specific fingerprints (non-Razorpay checkout/growth tools) ────
COMPETITOR_SIGNATURES = {
    "gokwik": {
        "patterns": [r"gokwik\.co", r"kwik\.checkout", r"gokwik-checkout",
                     r"window\.GoKwik", r"gokwik_token", r"__gokwik"],
        "display": "GoKwik",
        "category": "checkout_optimizer",
        "razorpay_alternative": "magic_checkout",
    },
    "cashfree": {
        "patterns": [r"cashfree\.com", r"cfwapi", r"cashfreeapps",
                     r"new CashFree", r"Cashfree\.init"],
        "display": "Cashfree",
        "category": "payment_gateway",
        "razorpay_alternative": "switch_to_razorpay",
    },
    "payu": {
        "patterns": [r"payumoney\.com", r"payu\.in", r"secure\.payu\.in",
                     r"PayU\.hashVerify", r"payubiz"],
        "display": "PayU",
        "category": "payment_gateway",
        "razorpay_alternative": "switch_to_razorpay",
    },
    "easebuzz": {
        "patterns": [r"easebuzz\.in", r"pay\.easebuzz", r"EaseBuzzCheckout",
                     r"easebuzz_key", r"initEasebuzz"],
        "display": "Easebuzz",
        "category": "payment_gateway",
        "razorpay_alternative": "switch_to_razorpay",
    },
    "shopflo": {
        "patterns": [r"shopflo\.co", r"cdn\.shopflo", r"shopflo_checkout",
                     r"window\.Shopflo"],
        "display": "Shopflo",
        "category": "checkout_optimizer",
        "razorpay_alternative": "magic_checkout",
    },
    "shiprocket_engage": {
        "patterns": [r"shiprocket\.in/engage", r"sr-checkout", r"shiprocketengage"],
        "display": "Shiprocket Engage",
        "category": "checkout_optimizer",
        "razorpay_alternative": "magic_checkout",
    },
    "simpl": {
        "patterns": [r"getsimpl\.com", r"simpl\.credit", r"window\.Simpl"],
        "display": "Simpl (BNPL)",
        "category": "bnpl",
        "razorpay_alternative": "emi",
    },
    "zestmoney": {
        "patterns": [r"zestmoney\.in", r"zestpay", r"ZestMoney\.init"],
        "display": "ZestMoney",
        "category": "bnpl",
        "razorpay_alternative": "emi",
    },
    "lazypay": {
        "patterns": [r"lazypay\.in", r"LazyPay\.init", r"lazypay-sdk"],
        "display": "LazyPay",
        "category": "bnpl",
        "razorpay_alternative": "emi",
    },
    "billdesk": {
        "patterns": [r"billdesk\.com", r"pgi\.billdesk"],
        "display": "BillDesk",
        "category": "payment_gateway",
        "razorpay_alternative": "switch_to_razorpay",
    },
}

# ── Meta-tag generator signals ────────────────────────────────────────────────
PLATFORM_META_SIGNALS = {
    "shopify":     [r"shopify", r"Shopify\.theme"],
    "woocommerce": [r"woocommerce", r"wc-ajax", r"WooCommerce"],
    "magento":     [r"Magento", r"mage/"],
    "prestashop":  [r"PrestaShop"],
    "opencart":    [r"opencart", r"OpenCart"],
    "custom":      [],
}

UPI_PATTERNS          = [r"upi", r"bhim", r"gpay", r"google.pay", r"phonepe", r"paytm", r"bharat.pay"]
COD_PATTERNS          = [r"cash.on.delivery", r"\bcod\b", r"pay.on.delivery"]
SUBSCRIPTION_PATTERNS = [r"subscription", r"subscribe", r"recurring", r"monthly.plan", r"yearly.plan"]
INTERNATIONAL_PATTERNS= [r"usd", r"eur", r"gbp", r"\$\s*\d", r"international.shipping", r"worldwide"]
PRICE_PATTERN         = re.compile(r"(?:₹|rs\.?\s*|inr\s*)\s*(\d[\d,]*)", re.I)


async def analyze_payments(html: str, url: str, is_https: bool) -> dict:
    soup = BeautifulSoup(html, "lxml")
    lower_html = html.lower()
    details = {}
    score = 0

    # ── Build combined scan surface ───────────────────────────────────────────
    script_srcs     = " ".join(t.get("src", "") for t in soup.find_all("script", src=True))
    inline_js       = " ".join(t.get_text() for t in soup.find_all("script") if not t.get("src"))
    form_actions    = " ".join(f.get("action", "") for f in soup.find_all("form"))
    meta_contents   = " ".join(
        (m.get("content", "") + " " + m.get("name", "") + " " + m.get("property", ""))
        for m in soup.find_all("meta")
    )
    link_hrefs      = " ".join(l.get("href", "") for l in soup.find_all("link"))
    all_text        = " ".join([script_srcs, inline_js, form_actions, meta_contents, link_hrefs, lower_html])

    # ── HTTPS (5 pts) ─────────────────────────────────────────────────────────
    details["is_https"] = is_https
    details["https_score"] = 5 if is_https else 0
    if is_https:
        score += 5

    # ── Payment gateways (10 pts) ─────────────────────────────────────────────
    detected_gateways = []
    for gateway, patterns in GATEWAY_SIGNATURES.items():
        if any(re.search(p, all_text, re.I) for p in patterns):
            detected_gateways.append(gateway)

    details["gateways_detected"] = detected_gateways
    details["gateway_score"] = 10 if detected_gateways else 0
    if detected_gateways:
        score += 10

    # ── Competitor detection ──────────────────────────────────────────────────
    detected_competitors = []
    for name, cfg in COMPETITOR_SIGNATURES.items():
        if any(re.search(p, all_text, re.I) for p in cfg["patterns"]):
            detected_competitors.append({
                "id": name,
                "display": cfg["display"],
                "category": cfg["category"],
                "razorpay_alternative": cfg["razorpay_alternative"],
            })
    details["competitors"] = detected_competitors

    # ── Platform detection ────────────────────────────────────────────────────
    generator = soup.find("meta", attrs={"name": "generator"})
    gen_content = (generator.get("content", "") if generator else "").lower()
    platform = "unknown"
    for p, patterns in PLATFORM_META_SIGNALS.items():
        if patterns and any(re.search(pat, gen_content + all_text, re.I) for pat in patterns):
            platform = p
            break
    details["platform"] = platform

    # ── UPI + payment methods (5 pts) ─────────────────────────────────────────
    has_upi = any(re.search(p, lower_html) for p in UPI_PATTERNS)
    details["has_upi"] = has_upi
    method_count = len(detected_gateways) + (1 if has_upi else 0)
    if method_count >= 2 or (detected_gateways and has_upi):
        score += 5; details["payment_methods_score"] = 5
    elif detected_gateways or has_upi:
        score += 3; details["payment_methods_score"] = 3
    else:
        details["payment_methods_score"] = 0

    # ── Cart / checkout flow (5 pts) ──────────────────────────────────────────
    has_cart = bool(
        soup.find("a", href=re.compile(r"cart|checkout|basket", re.I))
        or soup.find(class_=re.compile(r"cart|checkout|basket", re.I))
        or re.search(r"add.to.cart|buy.now|checkout|add to bag", lower_html)
    )
    details["has_cart"] = has_cart
    details["cart_score"] = 5 if has_cart else 0
    if has_cart:
        score += 5

    # ── AOV estimation ────────────────────────────────────────────────────────
    prices_clean = []
    for p in PRICE_PATTERN.findall(lower_html):
        try:
            v = int(p.replace(",", ""))
            if 199 <= v <= 200000:
                prices_clean.append(v)
        except ValueError:
            pass
    prices_clean.sort()
    aov_estimate = prices_clean[len(prices_clean) // 2] if prices_clean else None
    details["aov_estimate"] = aov_estimate
    details["price_samples"] = prices_clean[:5]

    # ── Extra signals ─────────────────────────────────────────────────────────
    has_cod          = any(re.search(p, lower_html) for p in COD_PATTERNS)
    has_subscription = any(re.search(p, lower_html) for p in SUBSCRIPTION_PATTERNS)
    has_international= any(re.search(p, lower_html) for p in INTERNATIONAL_PATTERNS)
    details.update(has_cod=has_cod, has_subscription=has_subscription, has_international=has_international)

    return {
        "score": min(score, 25),
        "details": details,
        "gateways": detected_gateways,
        "competitors": detected_competitors,
        "aov_estimate": aov_estimate,
        "has_upi": has_upi,
        "has_cod": has_cod,
        "has_subscription": has_subscription,
        "has_international": has_international,
    }
