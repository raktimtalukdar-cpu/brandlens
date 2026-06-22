"""
Recommendations engine — builds structured, actionable suggestions with
copy-paste code snippets for every gap found in the analysis.
"""
from models import Recommendation


# ── Razorpay product catalogue ────────────────────────────────────────────────
RAZORPAY_PRODUCTS = {
    "payment_gateway": dict(
        title="Add Razorpay Payment Gateway",
        description="No payment gateway detected. Accept cards, UPI, net banking, and wallets — India's most complete payment stack with zero setup fee.",
        priority="critical", icon="CreditCard",
        cta="Start for Free", cta_url="https://razorpay.com/payment-gateway/",
        steps=[
            "Create a free Razorpay account at razorpay.com",
            "Complete KYC (takes ~2 business days)",
            "Get your Key ID and Key Secret from Dashboard → Settings → API Keys",
            "Add the checkout script to your website's <head>",
            "Create a payment button handler using the snippet below",
        ],
        code_snippet="""<script src="https://checkout.razorpay.com/v1/checkout.js"></script>
<script>
  var options = {
    key: "YOUR_KEY_ID",          // Replace with your Key ID
    amount: 50000,                // Amount in paise (50000 = ₹500)
    currency: "INR",
    name: "Your Brand Name",
    description: "Order #12345",
    image: "https://yourdomain.com/logo.png",
    handler: function(response) {
      // Send response.razorpay_payment_id to your server
      alert("Payment successful: " + response.razorpay_payment_id);
    },
    prefill: { name: "", email: "", contact: "" },
    theme: { color: "#2C73FF" }
  };
  var rzp = new Razorpay(options);
  document.getElementById("pay-btn").addEventListener("click", () => rzp.open());
</script>
<button id="pay-btn">Pay ₹500</button>""",
        code_language="html",
    ),
    "switch_to_razorpay": dict(
        title="Switch to Razorpay",
        description="You have a competitor gateway — Razorpay offers lower MDR (starting at 2%), T+1 settlements, and 99.99% uptime. Most D2C brands save 0.3–0.5% on fees.",
        priority="high", icon="RefreshCw",
        cta="Compare & Switch", cta_url="https://razorpay.com/payment-gateway/",
        steps=[
            "Sign up at razorpay.com (takes 5 min, no setup fee)",
            "Run both gateways in parallel for 2 weeks to compare success rates",
            "Replace your existing gateway's SDK with Razorpay's checkout.js",
            "Update your payment webhook URL in your backend",
            "Test end-to-end with ₹1 transaction before going live",
        ],
        code_snippet="""<!-- Replace your existing gateway script with this -->
<script src="https://checkout.razorpay.com/v1/checkout.js"></script>

<!-- Webhook endpoint (add to your backend) -->
POST /api/razorpay/webhook
Headers: X-Razorpay-Signature (validate with your webhook secret)

// Verify webhook signature (Node.js example)
const crypto = require('crypto');
const expectedSig = crypto
  .createHmac('sha256', process.env.RAZORPAY_WEBHOOK_SECRET)
  .update(JSON.stringify(req.body))
  .digest('hex');
if (expectedSig !== req.headers['x-razorpay-signature']) {
  return res.status(400).send('Invalid signature');
}""",
        code_language="javascript",
    ),
    "competitor_gokwik": dict(
        title="Replace GoKwik with Razorpay Magic Checkout",
        description="GoKwik detected. Razorpay Magic Checkout covers the same 1-click checkout use case but with a 100M+ shopper network, built-in risk engine, and no extra per-order fee.",
        priority="high", icon="Zap",
        cta="See Magic Checkout", cta_url="https://razorpay.com/magic-checkout/",
        steps=[
            "Sign up for Razorpay Magic Checkout (free for existing Razorpay merchants)",
            "Remove the GoKwik SDK script from your site head",
            "Add Magic Checkout's one-line integration",
            "Enable address pre-fill and COD intelligence in the dashboard",
            "A/B test Magic Checkout vs your current flow for 2 weeks",
        ],
        code_snippet="""<!-- Remove GoKwik script and replace with: -->
<script src="https://cdn.razorpay.com/static/magic/1.0/checkout.js"
  data-key="YOUR_KEY_ID"
  data-magic="true">
</script>""",
        code_language="html",
    ),
    "competitor_cashfree": dict(
        title="Migrate from Cashfree to Razorpay",
        description="Cashfree detected. Razorpay offers better UPI success rates (2–3% higher), faster T+1 settlements, and a unified dashboard for payments + payouts + banking.",
        priority="high", icon="RefreshCw",
        cta="Compare Pricing", cta_url="https://razorpay.com/payment-gateway/",
        steps=[
            "Export last 3 months of transaction data from Cashfree for benchmarking",
            "Create Razorpay account and complete KYC",
            "Swap Cashfree SDK → Razorpay checkout.js (API format is similar)",
            "Update webhook URL and signature verification logic",
            "Monitor success rates for 30 days post-migration",
        ],
        code_snippet="""// Cashfree SDK (remove this):
// cashfree.checkout({ paymentSessionId: "..." });

// Replace with Razorpay (equivalent flow):
const options = {
  key: process.env.RAZORPAY_KEY_ID,
  order_id: order.id,    // Create order server-side first
  handler: async (response) => {
    await fetch('/api/verify-payment', {
      method: 'POST',
      body: JSON.stringify(response)
    });
  }
};
new Razorpay(options).open();""",
        code_language="javascript",
    ),
    "competitor_payu": dict(
        title="Switch from PayU to Razorpay",
        description="PayU detected. Razorpay has 30% lower checkout drop-off, modern APIs, and a developer-friendly dashboard vs PayU's dated integration experience.",
        priority="high", icon="RefreshCw",
        cta="Switch to Razorpay", cta_url="https://razorpay.com/payment-gateway/",
        steps=[
            "Note your current PayU MDR rates for comparison",
            "Sign up for Razorpay — negotiate rates if GMV > ₹10L/month",
            "Replace PayU's bolt.js with Razorpay's checkout.js",
            "Migrate your server-side hash validation to Razorpay signature verification",
            "Redirect PayU webhook → Razorpay webhook endpoint",
        ],
        code_snippet="""// PayU hash generation (remove):
// var hash = sha512(key|txnid|amount|productinfo|firstname|email|...|salt);

// Razorpay order creation (replace with):
// Server-side (Node.js):
const razorpay = new Razorpay({ key_id: KEY, key_secret: SECRET });
const order = await razorpay.orders.create({
  amount: amount * 100,  // in paise
  currency: 'INR',
  receipt: `receipt_${Date.now()}`,
});
// Send order.id to frontend""",
        code_language="javascript",
    ),
    "competitor_easebuzz": dict(
        title="Upgrade from Easebuzz to Razorpay",
        description="Easebuzz detected. Razorpay handles 10x more transaction volume, has better fraud detection, and offers products (payouts, banking) that Easebuzz doesn't.",
        priority="high", icon="RefreshCw",
        cta="Explore Razorpay", cta_url="https://razorpay.com/payment-gateway/",
        steps=[
            "Create Razorpay account and verify your business",
            "Replace Easebuzz's payment form with Razorpay checkout.js",
            "Update your backend to use Razorpay's order creation API",
            "Implement Razorpay's webhook for payment confirmation",
            "Test with test keys before switching to live keys",
        ],
        code_snippet="""<!-- Remove Easebuzz form and replace with: -->
<form id="rzp-form">
  <button type="button" id="rzp-button">Pay Securely</button>
</form>
<script src="https://checkout.razorpay.com/v1/checkout.js"></script>
<script>
  // Create order on your server first, then:
  const rzp = new Razorpay({
    key: "YOUR_KEY_ID",
    order_id: "order_XXXXXXXXXX",  // from server
    name: "Your Store",
    handler: (res) => console.log(res.razorpay_payment_id)
  });
  document.getElementById("rzp-button").onclick = () => rzp.open();
</script>""",
        code_language="html",
    ),
    "emi": dict(
        title="Offer EMI & Cardless EMI",
        description="High AOV detected — cart abandonment spikes above ₹3,000. Razorpay EMI (including no-cost EMI + cardless EMI via Snapmint/ICICI) boosts conversions by 25–40%.",
        priority="high", icon="Banknote",
        cta="Explore EMI Options", cta_url="https://razorpay.com/emi/",
        steps=[
            "Enable EMI in your Razorpay Dashboard → Payment Methods → EMI",
            "Enable 'No Cost EMI' — the most popular option (Razorpay absorbs cost)",
            "Add EMI messaging near your price tags using the snippet below",
            "Enable Cardless EMI (ZestMoney, Snapmint) for shoppers without credit cards",
            "Set the EMI starting-amount threshold to match your lowest product price",
        ],
        code_snippet="""<!-- Add EMI messaging near price display -->
<p class="emi-label">
  EMI starting from
  <strong>₹<span id="emi-amount"></span>/month</strong>
  <a href="#" onclick="showEmiCalculator()">View all plans →</a>
</p>

<script>
  // Calculate 3-month EMI display
  const productPrice = 4999;
  document.getElementById('emi-amount').textContent =
    Math.ceil(productPrice / 3).toLocaleString('en-IN');
</script>

<!-- In Razorpay checkout options, enable EMI: -->
<script>
  var options = {
    key: "YOUR_KEY_ID",
    amount: 499900,  // ₹4,999 in paise
    config: {
      display: {
        blocks: { emi: { name: "Pay in EMI", instruments: [{ method: "emi" }] } },
        sequence: ["block.emi"],
        preferences: { show_default_blocks: true }
      }
    }
  };
</script>""",
        code_language="html",
    ),
    "buyer_protection": dict(
        title="Add Razorpay Trust Badge",
        description="Low-traffic stores see 30% higher conversions with payment trust badges. Razorpay Buyer Protection gives customers security and you a credibility seal.",
        priority="high", icon="ShieldCheck",
        cta="Add Trust Badge", cta_url="https://razorpay.com/trust-badge/",
        steps=[
            "Log in to Razorpay Dashboard → Settings → Checkout → Trust Badge",
            "Enable Buyer Protection for your account",
            "Copy the trust badge embed code",
            "Place the badge near your Add to Cart / Buy Now button",
            "Also add it in the footer next to payment method icons",
        ],
        code_snippet="""<!-- Place near checkout button or in footer -->
<div class="razorpay-trust-badge">
  <img
    src="https://cdn.razorpay.com/static/assets/razorpay-guar-badge.png"
    alt="Secured by Razorpay"
    width="150"
    loading="lazy"
  />
</div>

<!-- Or use the official embed script (replace YOUR_KEY_ID): -->
<script
  src="https://cdn.razorpay.com/static/embed_btn/bundle.js"
  defer
></script>
<div
  class="razorpay-embed-btn"
  data-url="https://pages.razorpay.com/YOUR_PAYMENT_PAGE_ID"
  data-text="Pay Now"
  data-color="#2C73FF"
  data-size="large"
>
</div>""",
        code_language="html",
    ),
    "magic_checkout": dict(
        title="Enable Magic Checkout (1-Click)",
        description="Slow site + long checkout = drop-off. Razorpay Magic Checkout pre-fills address & payment for 100M+ known customers — cuts checkout time to under 20 seconds.",
        priority="high", icon="Zap",
        cta="Enable 1-Click Checkout", cta_url="https://razorpay.com/magic-checkout/",
        steps=[
            "Ensure you have an active Razorpay payment gateway integration",
            "Enable Magic Checkout in Dashboard → Settings → Magic Checkout",
            "Replace standard checkout.js with the Magic Checkout version",
            "Add the magic: true flag to your checkout options",
            "Optionally enable COD intelligence to reduce RTO",
        ],
        code_snippet="""<script src="https://checkout.razorpay.com/v1/checkout.js"></script>
<script>
  var options = {
    key: "YOUR_KEY_ID",
    order_id: "order_XXXX",
    // Enable Magic Checkout:
    config: {
      magic: {
        enabled: true,
        prefill: true,           // Pre-fill address from 100M+ shopper DB
        cod_intelligence: true,  // Smart COD eligibility check
      }
    },
    handler: function(response) {
      verifyPayment(response);
    }
  };
  new Razorpay(options).open();
</script>""",
        code_language="html",
    ),
    "upi": dict(
        title="Enable UPI & QR Code Payments",
        description="UPI is 60%+ of Indian digital payments. Add Razorpay UPI and display a QR code at checkout for mobile-first buyers who prefer UPI over cards.",
        priority="medium", icon="Smartphone",
        cta="Add UPI Payments", cta_url="https://razorpay.com/accept-payments/upi/",
        steps=[
            "Enable UPI in Dashboard → Settings → Payment Methods → UPI",
            "Add UPI intent (GPay, PhonePe, Paytm) alongside UPI collect",
            "Display a UPI QR code on your checkout/payment page",
            "Add UPI payment logos near your checkout button for recognition",
            "Test UPI flow on a real Android device before going live",
        ],
        code_snippet="""<!-- Show UPI payment logos for recognition -->
<div class="payment-methods">
  <img src="https://cdn.razorpay.com/static/assets/logo/upi.svg" alt="UPI" height="24" />
  <img src="https://cdn.razorpay.com/static/assets/logo/gpay.svg" alt="GPay" height="24" />
  <img src="https://cdn.razorpay.com/static/assets/logo/phonepe.svg" alt="PhonePe" height="24" />
  <img src="https://cdn.razorpay.com/static/assets/logo/paytm.svg" alt="Paytm" height="24" />
</div>

<!-- In Razorpay checkout config, prefer UPI: -->
<script>
  config: {
    display: {
      blocks: { upi: { name: "Pay via UPI", instruments: [{ method: "upi" }] } },
      sequence: ["block.upi"],   // Show UPI first
      preferences: { show_default_blocks: true }
    }
  }
</script>""",
        code_language="html",
    ),
    "international": dict(
        title="Accept International Payments",
        description="Expand to NRI and global customers. Razorpay International supports 100+ currencies, auto-conversion, and lower forex fees than most banks.",
        priority="medium", icon="Globe",
        cta="Go Global", cta_url="https://razorpay.com/accept-payments/international/",
        steps=[
            "Apply for International Payments in Dashboard → Settings → International",
            "Submit required documents (business registration, turnover proof)",
            "Add currency selector to your product pages",
            "Update Razorpay checkout options to accept multiple currencies",
            "Display international shipping options and duties clearly",
        ],
        code_snippet="""<!-- Currency selector near price -->
<select id="currency" onchange="updatePrice()">
  <option value="INR">₹ INR</option>
  <option value="USD">$ USD</option>
  <option value="GBP">£ GBP</option>
</select>

<!-- In Razorpay checkout: -->
<script>
  var options = {
    key: "YOUR_KEY_ID",
    amount: 50000,
    currency: document.getElementById('currency').value, // dynamic
    // International cards are auto-accepted once enabled in dashboard
  };
</script>""",
        code_language="html",
    ),
    "smart_collect": dict(
        title="Automate COD with Smart Collect",
        description="COD detected — manual reconciliation causes RTOs and cash leakage. Razorpay Smart Collect auto-matches bank transfers, UPI refs, and COD payments.",
        priority="medium", icon="Landmark",
        cta="Automate Collections", cta_url="https://razorpay.com/smart-collect/",
        steps=[
            "Enable Smart Collect in Dashboard → Products → Smart Collect",
            "Generate unique Virtual Accounts (VA) per order using the API",
            "Send the VA details (UPI ID / bank account) to the customer via SMS/WhatsApp",
            "Webhook fires automatically when payment is received — no manual matching",
            "Set up auto-expiry on VAs after 48h to prevent stale collections",
        ],
        code_snippet="""// Create Virtual Account per order (Node.js / Python equivalent)
// POST https://api.razorpay.com/v1/virtual_accounts
{
  "receivers": { "types": ["bank_account", "vpa"] },
  "description": "Order #12345",
  "amount": 149900,         // ₹1,499 in paise
  "customer_id": "cust_XXX",
  "close_by": 1735689600,   // 48h expiry timestamp
  "notify": {
    "sms": true,
    "email": true
  }
}
// Response gives: virtual_account.receivers[].ifsc / account_number / vpa
// Send these to customer. Webhook 'virtual_account.credited' fires on payment.""",
        code_language="json",
    ),
    "subscriptions": dict(
        title="Launch Subscription / Recurring Plans",
        description="No subscription model detected — recurring revenue has 5x higher LTV vs one-time buyers. Razorpay Subscriptions supports UPI Autopay, cards, and net banking.",
        priority="low", icon="Repeat",
        cta="Set Up Subscriptions", cta_url="https://razorpay.com/subscriptions/",
        steps=[
            "Create a Plan in Dashboard → Products → Subscriptions → Plans",
            "Set billing cycle (monthly/quarterly/yearly) and amount",
            "Create a Subscription link and embed it on your site",
            "Add 'Subscribe & Save' option next to one-time purchase on product pages",
            "Set up dunning (retry logic) for failed payments in dashboard settings",
        ],
        code_snippet="""// Create subscription plan (API):
POST https://api.razorpay.com/v1/plans
{
  "period": "monthly",
  "interval": 1,
  "item": {
    "name": "Monthly Replenishment Plan",
    "amount": 49900,   // ₹499/month in paise
    "currency": "INR"
  }
}

// Then create subscription for a customer:
POST https://api.razorpay.com/v1/subscriptions
{
  "plan_id": "plan_XXXX",
  "total_count": 12,      // 12 months
  "quantity": 1,
  "customer_notify": 1,
  "notify_info": { "notify_phone": "9876543210", "notify_email": "user@email.com" }
}
// Send subscription.short_url to customer to complete mandate""",
        code_language="json",
    ),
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
    competitors=None,
) -> tuple:
    razorpay_recs = []
    general_recs  = []
    live          = set(superleap_live_products or [])
    comp_ids      = {c["id"] for c in (competitors or [])}

    perf_score    = categories["performance"].score
    seo_score     = categories["seo"].score
    trust_score   = categories["trust"].score
    llm_score     = categories.get("llm", type("", (), {"score": 20})()).score
    seo_details   = categories["seo"].details
    trust_details = categories["trust"].details
    content_det   = categories["content"].details
    perf_details  = categories["performance"].details

    # ── Razorpay recommendations ──────────────────────────────────────────────

    # "Payment signals" = any evidence the site has a checkout/payment setup.
    # If present, we never say "Add a payment gateway" — we say "Switch to Razorpay".
    # Homepage scraping often misses gateway scripts that only load on /checkout.
    payment_signals = bool(
        gateways or comp_ids or has_upi or has_cod
        or (live & {"Card", "UPI", "Netbanking", "magic_checkout"})
        or categories["checkout"].details.get("has_cart")
    )

    # Competitor-specific switch recommendations (highest priority)
    if "gokwik" in comp_ids:
        razorpay_recs.append(_make("competitor_gokwik"))
    elif "cashfree" in comp_ids:
        razorpay_recs.append(_make("competitor_cashfree"))
    elif "payu" in comp_ids:
        razorpay_recs.append(_make("competitor_payu"))
    elif "easebuzz" in comp_ids:
        razorpay_recs.append(_make("competitor_easebuzz"))
    elif "razorpay" not in gateways and not (live & {"Card", "UPI", "Netbanking"}):
        if payment_signals:
            # Site has payments somewhere — offer to switch, not onboard from scratch
            razorpay_recs.append(_make("switch_to_razorpay"))
        else:
            # Genuinely no payment evidence at all
            razorpay_recs.append(_make("payment_gateway"))

    if "affordability" not in live and aov_estimate and aov_estimate >= 3000:
        razorpay_recs.append(_make("emi"))

    if traffic_estimate in ("low", "low-medium"):
        razorpay_recs.append(_make("buyer_protection"))

    if "magic_checkout" not in live and perf_score <= 12 and "gokwik" not in comp_ids:
        razorpay_recs.append(_make("magic_checkout"))

    if "UPI" not in live and not has_upi:
        razorpay_recs.append(_make("upi"))

    if "cross_border" not in live and not has_international:
        razorpay_recs.append(_make("international"))

    if "smart_collect" not in live and has_cod:
        razorpay_recs.append(_make("smart_collect"))

    if "Cards Recurring" not in live and not has_subscription:
        razorpay_recs.append(_make("subscriptions"))

    if llm_score < 10:
        razorpay_recs.append(Recommendation(
            type="razorpay", priority="medium", icon="Brain",
            title="Boost AI Search Visibility with Payment Pages",
            description=f"LLM score is {llm_score}/20. Razorpay's hosted payment pages create structured, crawlable product+price content that AI search engines (Perplexity, Google AI Overviews) can index — driving discovery traffic.",
            steps=[
                "Create a Razorpay Payment Page for your top 3 products",
                "Add the payment page URL to your product pages as a canonical CTA",
                "Enable product schema on the payment page (Razorpay adds it automatically)",
                "Share the payment page link in WhatsApp, Instagram bio, and email campaigns",
            ],
            code_snippet="""<!-- Link to Razorpay hosted payment page -->
<a href="https://pages.razorpay.com/YOUR_PAYMENT_PAGE_SLUG"
   target="_blank"
   rel="noopener">
  Buy Now — Secured by Razorpay
</a>

<!-- The hosted page includes structured data automatically:
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Your Product",
  "offers": {
    "@type": "Offer",
    "price": "999",
    "priceCurrency": "INR",
    "availability": "https://schema.org/InStock"
  }
}
-->""",
            code_language="html",
            cta="Create Payment Page",
            cta_url="https://razorpay.com/payment-pages/",
        ))

    # ── General website recommendations ──────────────────────────────────────

    # HTTPS
    if not is_https:
        general_recs.append(Recommendation(
            type="general", priority="critical", icon="Lock",
            title="Enable HTTPS / SSL Certificate",
            description="Your site runs on HTTP — payment gateways, SEO, and customer trust all require HTTPS. Get a free certificate via Let's Encrypt in minutes.",
            steps=[
                "Check if your hosting provider offers free SSL (most do: Hostinger, GoDaddy, Cloudflare)",
                "If on a VPS, install Certbot: sudo apt install certbot",
                "Run: sudo certbot --apache (or --nginx) -d yourdomain.com",
                "Set up auto-renewal: sudo certbot renew --dry-run",
                "Force HTTPS redirect in your server config using the snippet below",
            ],
            code_snippet="""# Nginx — force HTTPS redirect (add to nginx.conf):
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$host$request_uri;
}

# Apache — add to .htaccess:
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]

# Cloudflare (easiest) — Dashboard → SSL/TLS → Full (strict)""",
            code_language="nginx",
        ))

    # SEO issues
    seo_fixes = []
    seo_snippets = []

    if not seo_details.get("title"):
        seo_fixes.append("Add a descriptive <title> tag (50–60 characters)")
        seo_snippets.append('<title>Buy [Product Category] Online | [Brand Name] — Free Shipping</title>')
    elif seo_details.get("title_length", 0) > 60:
        seo_fixes.append(f"Shorten your title to under 60 chars (currently {seo_details.get('title_length')} chars)")

    if not seo_details.get("meta_description"):
        seo_fixes.append("Add a <meta name=\"description\"> (150–160 characters)")
        seo_snippets.append('<meta name="description" content="Shop [product type] at [Brand]. Free shipping on orders above ₹499. [1–2 USPs]. Easy 15-day returns.">')

    if seo_details.get("schema_count", 0) == 0:
        seo_fixes.append("Add Product JSON-LD schema markup for rich Google snippets")

    if seo_details.get("h1_count", 0) == 0:
        seo_fixes.append("Add exactly one <h1> tag describing the page content")
    elif seo_details.get("h1_count", 0) > 1:
        seo_fixes.append(f"Reduce to one <h1> tag (you have {seo_details.get('h1_count')})")

    if seo_details.get("images_missing_alt", 0) > 0:
        seo_fixes.append(f"Add alt text to {seo_details.get('images_missing_alt')} images missing it")

    if seo_fixes:
        snippet_code = "\n".join(seo_snippets) if seo_snippets else None
        if seo_details.get("schema_count", 0) == 0:
            snippet_code = (snippet_code or "") + """

<!-- Product JSON-LD schema — paste inside <head>: -->
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Your Product Name",
  "image": ["https://yourdomain.com/product.jpg"],
  "description": "Detailed product description here.",
  "brand": { "@type": "Brand", "name": "Your Brand" },
  "offers": {
    "@type": "Offer",
    "url": "https://yourdomain.com/product",
    "priceCurrency": "INR",
    "price": "999",
    "availability": "https://schema.org/InStock",
    "seller": { "@type": "Organization", "name": "Your Brand" }
  }
}
</script>"""
        general_recs.append(Recommendation(
            type="general", priority="high", icon="Search",
            title="Fix SEO Gaps",
            description=f"Found {len(seo_fixes)} SEO issue(s) limiting your Google ranking.",
            steps=seo_fixes[:5],
            code_snippet=snippet_code.strip() if snippet_code else None,
            code_language="html",
        ))

    # Performance
    if perf_score < 12:
        cdn_tip = "No CDN detected — add Cloudflare (free plan)" if not perf_details.get("cdn_detected") else ""
        compress_tip = "Enable gzip/brotli compression on your server" if not perf_details.get("compression_enabled") else ""
        script_tip = f"Reduce external scripts ({perf_details.get('external_scripts', '?')} found) by deferring non-critical JS" if perf_details.get("external_scripts", 0) > 10 else ""
        steps = [s for s in [
            compress_tip, cdn_tip, script_tip,
            "Convert all images to WebP format (saves 25–35% size)",
            "Add loading='lazy' to all below-fold images",
            "Minify CSS and JS — use a build tool or CDN auto-minify",
        ] if s]
        general_recs.append(Recommendation(
            type="general", priority="high", icon="Gauge",
            title="Improve Page Load Speed",
            description=f"Performance score is {perf_score}/20. Every 1s delay = 7% conversion loss.",
            steps=steps[:5],
            code_snippet="""<!-- 1. Add lazy loading to images: -->
<img src="product.jpg" alt="Product" loading="lazy" width="800" height="600">

<!-- 2. Preload hero image (add to <head>): -->
<link rel="preload" href="/hero-image.webp" as="image" type="image/webp">

<!-- 3. Defer non-critical JS: -->
<script src="analytics.js" defer></script>

<!-- 4. Convert images to WebP (CLI): -->
<!-- npx sharp-cli --input "*.jpg" --output "./webp/" --format webp -->

<!-- 5. Add Cloudflare (free CDN) — just change your domain nameservers,
     Cloudflare auto-compresses and caches your assets globally. -->""",
            code_language="html",
        ))

    # Trust: return policy
    if not trust_details.get("has_return_policy"):
        general_recs.append(Recommendation(
            type="general", priority="high", icon="RotateCcw",
            title="Publish a Return & Refund Policy",
            description="No return policy detected. This single page can reduce cart abandonment by 15–20% — customers need to know they're protected before buying.",
            steps=[
                "Create a /returns or /refund-policy page on your website",
                "Cover: return window (e.g. 15 days), condition of item, how to initiate",
                "Link it in your site footer and on product pages near the price",
                "Add a one-line summary near your Buy button: '15-day easy returns'",
            ],
            code_snippet="""<!-- Paste this return policy template into your /returns page: -->

<h1>Return & Refund Policy</h1>
<p>Last updated: [Date]</p>

<h2>Returns</h2>
<p>We accept returns within <strong>15 days</strong> of delivery.
Items must be unused, unwashed, and in original packaging.</p>

<h2>How to Return</h2>
<ol>
  <li>Email us at returns@yourbrand.com with your order number</li>
  <li>We'll arrange a free pickup within 48 hours</li>
  <li>Refund processed within 5–7 business days to original payment method</li>
</ol>

<h2>Non-Returnable Items</h2>
<p>Customised/personalised items cannot be returned unless defective.</p>

<h2>Contact</h2>
<p>Questions? Email <a href="mailto:support@yourbrand.com">support@yourbrand.com</a>
or WhatsApp <a href="https://wa.me/91XXXXXXXXXX">+91-XXXXXXXXXX</a></p>

<!-- Add near Buy button: -->
<p class="return-badge">✓ 15-day easy returns &nbsp;|&nbsp; ✓ Free pickup</p>""",
            code_language="html",
        ))

    # Trust: no analytics
    if not trust_details.get("has_analytics"):
        general_recs.append(Recommendation(
            type="general", priority="medium", icon="BarChart2",
            title="Install Google Analytics 4 + Tag Manager",
            description="No analytics detected — you're flying blind. GA4 tracks which products get views, where customers drop off, and what drives conversions.",
            steps=[
                "Create a GA4 property at analytics.google.com → Admin → Create Property",
                "Create a GTM container at tagmanager.google.com",
                "Add the GTM snippet to every page's <head> and <body>",
                "Add GA4 as a tag inside GTM → Triggers: All Pages",
                "Set up a 'Purchase' conversion event in GA4 for checkout tracking",
            ],
            code_snippet="""<!-- 1. Google Tag Manager — paste in <head> (replace GTM-XXXX): -->
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','GTM-XXXX');</script>

<!-- 2. Paste immediately after <body> tag: -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-XXXX"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>

<!-- 3. Track purchase event (fire on thank-you page): -->
<script>
  dataLayer.push({
    event: 'purchase',
    ecommerce: {
      transaction_id: 'ORDER_ID',
      value: 999,
      currency: 'INR',
      items: [{ item_id: 'SKU_123', item_name: 'Product Name', price: 999 }]
    }
  });
</script>""",
            code_language="html",
        ))

    # Trust: no social media
    if not trust_details.get("has_social_media"):
        general_recs.append(Recommendation(
            type="general", priority="low", icon="Share2",
            title="Link Social Media Profiles",
            description="No social media links found. Instagram and YouTube builds brand credibility and drives repeat visitors — especially for D2C fashion/lifestyle brands.",
            steps=[
                "Add social links to your site footer",
                "Add Instagram and YouTube links near your About section",
                "Embed your latest Instagram feed on the homepage (use Elfsight or custom API)",
                "Add social share buttons on product pages",
            ],
            code_snippet="""<!-- Footer social links (replace URLs with your profiles): -->
<div class="social-links">
  <a href="https://instagram.com/yourbrand" target="_blank" rel="noopener"
     aria-label="Instagram">
    <svg ...><!-- Instagram SVG icon --></svg>
  </a>
  <a href="https://youtube.com/@yourbrand" target="_blank" rel="noopener"
     aria-label="YouTube">
    <svg ...><!-- YouTube SVG icon --></svg>
  </a>
  <a href="https://facebook.com/yourbrand" target="_blank" rel="noopener"
     aria-label="Facebook">
    <svg ...><!-- Facebook SVG icon --></svg>
  </a>
</div>

<!-- JSON-LD for brand social profiles (add to homepage <head>): -->
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "Your Brand",
  "url": "https://yourdomain.com",
  "sameAs": [
    "https://instagram.com/yourbrand",
    "https://youtube.com/@yourbrand",
    "https://facebook.com/yourbrand"
  ]
}
</script>""",
            code_language="html",
        ))

    # Content quality
    if content_det.get("readability_score", 0) < 5:
        tip = content_det.get("improvement_tip", "")
        general_recs.append(Recommendation(
            type="general", priority="medium", icon="FileText",
            title="Improve Product Descriptions",
            description=tip or "Thin product descriptions hurt SEO and conversions. Write benefit-led descriptions with specs, use-cases, and materials.",
            steps=[
                "Rewrite each product description using the Problem → Solution → Benefit structure",
                "Include key specs in a bullet list: material, dimensions, weight, care instructions",
                "Add at least 150 words per product page (Google needs content to rank it)",
                "Include customer use-case ('perfect for office, weekend outings, gym')",
                "Add an FAQ section with 3–5 common questions below each product",
            ],
            code_snippet="""<!-- Product description template: -->
<div class="product-description">
  <h2>About this product</h2>
  <p>[1–2 sentences: what it is and who it's for]</p>

  <h3>Key Features</h3>
  <ul>
    <li>✓ [Material / fabric / quality point]</li>
    <li>✓ [Fit / size / comfort point]</li>
    <li>✓ [Unique differentiator]</li>
    <li>✓ [Care instruction]</li>
  </ul>

  <h3>Specifications</h3>
  <table>
    <tr><td>Material</td><td>100% Cotton</td></tr>
    <tr><td>Fit</td><td>Regular Fit</td></tr>
    <tr><td>Sizes Available</td><td>XS, S, M, L, XL, XXL</td></tr>
    <tr><td>Wash Care</td><td>Machine wash cold, do not bleach</td></tr>
  </table>

  <details>
    <summary><strong>Frequently Asked Questions</strong></summary>
    <dl>
      <dt>What is the return policy?</dt>
      <dd>15-day easy returns. Free pickup.</dd>
      <dt>How do I find my size?</dt>
      <dd>Check our <a href="/size-guide">size guide</a>.</dd>
    </dl>
  </details>
</div>""",
            code_language="html",
        ))

    # LLM / AI discoverability
    llm_det = categories.get("llm")
    if llm_det and llm_score < 12:
        gap = llm_det.details.get("llm_gap", "")
        general_recs.append(Recommendation(
            type="general", priority="medium", icon="Brain",
            title="Optimise for AI Search Engines",
            description=gap or f"LLM score is {llm_score}/20 — your site is hard for AI search engines to understand.",
            steps=[
                "Add JSON-LD structured data for all products (Product, Offer, Brand)",
                "Add an FAQ schema on product and category pages",
                "Add Open Graph tags (og:title, og:description, og:image) to all pages",
                "Ensure key product info (price, material, availability) is in HTML — not just JS-rendered",
                "Add a clear <meta name='description'> summarising the page for AI crawlers",
            ],
            code_snippet="""<!-- FAQ Schema — paste in <head> of product pages: -->
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "What is your return policy?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "We offer 15-day hassle-free returns with free pickup."
      }
    },
    {
      "@type": "Question",
      "name": "Do you offer EMI?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Yes, we offer no-cost EMI via credit cards and cardless EMI starting ₹999/month."
      }
    }
  ]
}
</script>

<!-- Open Graph tags (paste in <head>): -->
<meta property="og:title" content="[Product Name] | [Brand]">
<meta property="og:description" content="[Product benefit in 1 sentence]. ₹[Price]. Free shipping.">
<meta property="og:image" content="https://yourdomain.com/product-hero.jpg">
<meta property="og:url" content="https://yourdomain.com/product-slug">
<meta property="og:type" content="product">""",
            code_language="html",
        ))

    return razorpay_recs, general_recs


def _make(key: str) -> Recommendation:
    p = RAZORPAY_PRODUCTS[key]
    return Recommendation(
        type="razorpay",
        priority=p["priority"],
        title=p["title"],
        description=p["description"],
        steps=p.get("steps", []),
        code_snippet=p.get("code_snippet"),
        code_language=p.get("code_language"),
        cta=p.get("cta"),
        cta_url=p.get("cta_url"),
        icon=p.get("icon"),
    )
