from models import Recommendation


RAZORPAY_PRODUCTS = {
    "payment_gateway": {
        "title": "Add Razorpay Payment Gateway",
        "description": "No payment gateway detected. Accept cards, UPI, net banking, and wallets with Razorpay — India's #1 payment gateway. Zero setup fee, 100+ payment modes.",
        "cta": "Start for Free",
        "cta_url": "https://razorpay.com/payment-gateway/",
        "icon": "CreditCard",
        "priority": "critical",
    },
    "switch_to_razorpay": {
        "title": "Switch to Razorpay",
        "description": "You have a payment gateway, but Razorpay offers lower MDR (starting at 2%), better UPI success rates, and faster settlements. Most D2C brands save 0.3–0.5% on fees.",
        "cta": "Compare & Switch",
        "cta_url": "https://razorpay.com/payment-gateway/",
        "icon": "RefreshCw",
        "priority": "high",
    },
    "emi": {
        "title": "Offer EMI & Cardless EMI",
        "description": "Your products are priced above ₹3,000 — the AOV where cart abandonment spikes. Razorpay EMI (including cardless EMI via Snapmint/ICICI) can increase conversions by 25–40%.",
        "cta": "Explore EMI Options",
        "cta_url": "https://razorpay.com/emi/",
        "icon": "Banknote",
        "priority": "high",
    },
    "buyer_protection": {
        "title": "Build Trust with Buyer Protection",
        "description": "New or low-traffic stores see 30% higher conversions with trust badges. Razorpay Buyer Protection gives your customers payment security and you a trust seal.",
        "cta": "Add Trust Badge",
        "cta_url": "https://razorpay.com/trust-badge/",
        "icon": "ShieldCheck",
        "priority": "high",
    },
    "magic_checkout": {
        "title": "Speed Up Checkout with Magic Checkout",
        "description": "Your site's performance score is low — every second of delay costs conversions. Razorpay Magic Checkout pre-fills address & payment for 100M+ known customers, reducing checkout time to under 20 seconds.",
        "cta": "Enable 1-Click Checkout",
        "cta_url": "https://razorpay.com/magic-checkout/",
        "icon": "Zap",
        "priority": "high",
    },
    "upi": {
        "title": "Enable UPI & QR Code Payments",
        "description": "UPI is India's most used payment method (60%+ of digital payments). Add Razorpay UPI and QR codes to capture mobile-first buyers who prefer UPI over cards.",
        "cta": "Add UPI Payments",
        "cta_url": "https://razorpay.com/accept-payments/upi/",
        "icon": "Smartphone",
        "priority": "medium",
    },
    "international": {
        "title": "Accept International Payments",
        "description": "Expand your reach globally with Razorpay International — accept USD, EUR, GBP, and 100+ currencies. Ideal if you're targeting NRI customers or exporting products.",
        "cta": "Go Global",
        "cta_url": "https://razorpay.com/accept-payments/international/",
        "icon": "Globe",
        "priority": "medium",
    },
    "smart_collect": {
        "title": "Manage COD & Bank Transfers with Smart Collect",
        "description": "COD detected on your website. Razorpay Smart Collect auto-reconciles COD orders and bank transfers — eliminate manual matching and reduce RTO losses.",
        "cta": "Automate Collections",
        "cta_url": "https://razorpay.com/smart-collect/",
        "icon": "Landmark",
        "priority": "medium",
    },
    "subscriptions": {
        "title": "Launch Subscription Plans",
        "description": "Recurring revenue is the most predictable revenue. Razorpay Subscriptions lets you set up monthly/yearly plans with auto-billing via UPI Autopay, cards, and net banking.",
        "cta": "Set Up Subscriptions",
        "cta_url": "https://razorpay.com/subscriptions/",
        "icon": "Repeat",
        "priority": "low",
    },
}


def build_recommendations(
    categories: dict,
    gateways,
    aov_estimate,
    traffic_estimate: str,
    is_https: bool,
    has_upi: bool,
    has_international: bool,
    has_cod: bool,
    has_subscription: bool,
    superleap_live_products=None,
) -> tuple:
    razorpay_recs = []
    general_recs = []
    live = set(superleap_live_products or [])  # Superleap confirmed live products

    perf_score = categories["performance"].score
    seo_score = categories["seo"].score
    trust_score = categories["trust"].score
    checkout_score = categories["checkout"].score
    llm_score = categories.get("llm", type("", (), {"score": 20})()).score

    # ── Razorpay recommendations (skip products already live in Superleap) ────

    if not gateways and not (live & {"Card", "UPI", "Netbanking", "magic_checkout"}):
        razorpay_recs.append(_make_razorpay("payment_gateway"))
    elif "razorpay" not in gateways and not (live & {"Card", "UPI", "Netbanking"}):
        razorpay_recs.append(_make_razorpay("switch_to_razorpay"))

    if "affordability" not in live and aov_estimate and aov_estimate >= 3000:
        razorpay_recs.append(_make_razorpay("emi"))

    if traffic_estimate in ("low", "low-medium"):
        razorpay_recs.append(_make_razorpay("buyer_protection"))

    if "magic_checkout" not in live and perf_score <= 12:
        razorpay_recs.append(_make_razorpay("magic_checkout"))

    if "UPI" not in live and not has_upi:
        razorpay_recs.append(_make_razorpay("upi"))

    if "cross_border" not in live and not has_international:
        razorpay_recs.append(_make_razorpay("international"))

    if "smart_collect" not in live and has_cod:
        razorpay_recs.append(_make_razorpay("smart_collect"))

    if "Cards Recurring" not in live and not has_subscription:
        razorpay_recs.append(_make_razorpay("subscriptions"))

    # LLM / AI discoverability gap → recommend Razorpay-powered trust signals
    if llm_score < 10:
        razorpay_recs.append(Recommendation(
            type="razorpay",
            priority="medium",
            title="Boost AI Search Visibility with Structured Data",
            description=f"Your LLM readability score is low ({llm_score}/20). AI search engines like Perplexity and Google AI Overviews struggle to surface your products. Adding Razorpay's hosted payment pages creates crawlable, structured product+price content that AI engines can index.",
            cta="Explore Payment Pages",
            cta_url="https://razorpay.com/payment-pages/",
            icon="Brain",
        ))

    # ── General website recommendations ──────────────────────────────────────

    if seo_score < 12:
        missing = []
        seo_details = categories["seo"].details
        if not seo_details.get("title"):
            missing.append("add a descriptive page title (50–60 characters)")
        if not seo_details.get("meta_description"):
            missing.append("write a meta description (150–160 characters)")
        if seo_details.get("schema_count", 0) == 0:
            missing.append("add Product schema markup (JSON-LD) for rich Google results")
        if seo_details.get("h1_count", 0) != 1:
            missing.append("use exactly one H1 tag per page")
        if missing:
            general_recs.append(Recommendation(
                type="general",
                priority="high",
                title="Fix Critical SEO Issues",
                description="Your SEO score is low. " + "; ".join(missing[:3]) + ".",
                icon="Search",
            ))

    if not is_https:
        general_recs.append(Recommendation(
            type="general",
            priority="critical",
            title="Enable HTTPS / SSL",
            description="Your site is not secured with HTTPS. This hurts SEO rankings, customer trust, and is required for payment gateways. Get a free SSL certificate via Let's Encrypt.",
            icon="Lock",
        ))

    if perf_score < 12:
        general_recs.append(Recommendation(
            type="general",
            priority="high",
            title="Improve Page Load Speed",
            description="Slow pages lose customers: a 1-second delay reduces conversions by 7%. Compress images (use WebP), enable lazy loading, reduce JavaScript bundles, and use a CDN.",
            icon="Gauge",
        ))

    if trust_score < 9:
        general_recs.append(Recommendation(
            type="general",
            priority="high",
            title="Add Trust Signals",
            description="Customers need reassurance before buying. Add a return/refund policy page, display contact details prominently, and collect product reviews.",
            icon="Star",
        ))

    trust_details = categories["trust"].details
    if not trust_details.get("has_return_policy"):
        general_recs.append(Recommendation(
            type="general",
            priority="medium",
            title="Publish a Return & Refund Policy",
            description="A clearly visible return policy reduces cart abandonment by up to 20%. Customers who see a hassle-free return policy buy more confidently.",
            icon="RotateCcw",
        ))

    content_details = categories["content"].details
    if content_details.get("readability_score", 0) < 5:
        general_recs.append(Recommendation(
            type="general",
            priority="medium",
            title="Improve Product Descriptions",
            description="Thin or generic product descriptions hurt SEO and conversions. Write detailed descriptions with benefits, specifications, use-cases, and high-quality images.",
            icon="FileText",
        ))

    if not trust_details.get("has_analytics"):
        general_recs.append(Recommendation(
            type="general",
            priority="medium",
            title="Install Analytics Tracking",
            description="You have no analytics detected. Add Google Analytics 4 + Google Tag Manager to track visitor behaviour, conversion funnels, and where customers drop off.",
            icon="BarChart2",
        ))

    if not trust_details.get("has_social_media"):
        general_recs.append(Recommendation(
            type="general",
            priority="low",
            title="Link Social Media Profiles",
            description="Add Instagram, Facebook, and YouTube links. Social proof through follower counts and content builds brand credibility for first-time visitors.",
            icon="Share2",
        ))

    return razorpay_recs, general_recs


def _make_razorpay(key: str) -> Recommendation:
    p = RAZORPAY_PRODUCTS[key]
    return Recommendation(
        type="razorpay",
        priority=p["priority"],
        title=p["title"],
        description=p["description"],
        cta=p.get("cta"),
        cta_url=p.get("cta_url"),
        icon=p.get("icon"),
    )
