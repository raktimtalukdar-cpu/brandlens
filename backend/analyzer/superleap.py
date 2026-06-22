"""
Superleap (Razorpay CRM) lookup — finds which Razorpay products a merchant is already live with.
Queries the Salesforce-backed Superleap CRM via the MCP execute_query tool.
Falls back gracefully if the domain isn't found or CRM is unreachable.
"""
import re
import httpx
from urllib.parse import urlparse
from typing import Optional


# Maps Superleap product__c enum values → human-readable names
PRODUCT_DISPLAY = {
    "magic_checkout":       "Magic Checkout",
    "UPI":                  "UPI Payments",
    "UPI Turbo":            "UPI Turbo",
    "Card":                 "Card Payments",
    "Wallet":               "Wallets",
    "Netbanking":           "Net Banking",
    "affordability":        "EMI / Affordability",
    "smart_collect":        "Smart Collect",
    "cross_border":         "International Payments",
    "x_payouts":            "Razorpay Payouts",
    "x_current_account":    "RazorpayX Current Account",
    "Payroll":              "Payroll",
    "Route":                "Route (Marketplace Payments)",
    "Optimizer":            "Payment Optimizer",
    "rzp_pos":              "Razorpay POS",
    "Cards Recurring":      "Card Recurring / Subscriptions",
    "whatsapp checkout":    "WhatsApp Checkout",
    "Early Settlement":     "Early Settlement",
    "Issuer Tokenization":  "Card Tokenization",
    "GCMS":                 "Gift Card Management",
    "gift_card":            "Gift Cards",
    "Reward Market Place":  "Reward Marketplace",
}

# Which products count as "has payment gateway"
GATEWAY_PRODUCTS = {"Card", "UPI", "Netbanking", "Wallet", "magic_checkout"}


def extract_domain(url: str) -> str:
    """Strip scheme, www, path — return bare domain like bewakoof.com"""
    parsed = urlparse(url if "://" in url else "https://" + url)
    host = parsed.netloc or parsed.path
    return re.sub(r"^www\.", "", host).lower().split("/")[0]


async def lookup_merchant_products(url: str, mcp_execute_query_fn) -> dict:
    """
    Look up a merchant in Superleap by domain and return their live Razorpay products.

    Returns:
        {
            "found": bool,
            "merchant_id": str | None,
            "account_name": str | None,
            "live_products": list[str],   # Superleap slugs e.g. ["magic_checkout", "UPI"]
            "live_product_names": list[str],  # human-readable
            "l30d_gmv": float | None,
        }
    """
    domain = extract_domain(url)
    domain_variants = [domain, f"www.{domain}", f"https://{domain}", f"https://www.{domain}"]

    # Step 1: find the Account by website/domain
    account_id = None
    account_name = None
    merchant_id = None

    for variant in domain_variants:
        try:
            result = await mcp_execute_query_fn(
                object_slug="account",
                query=f"""
                    SELECT id, name, Merchant_ID__c, Website, Domain__c, domains_list
                    FROM account
                    WHERE Website ILIKE '%{domain}%'
                       OR Domain__c ILIKE '%{domain}%'
                       OR domains_list ILIKE '%{domain}%'
                    LIMIT 5
                """,
            )
            records = result.get("records", [])
            if records:
                # Pick the best match — prefer exact domain match
                best = _pick_best_account(records, domain)
                if best:
                    account_id = best.get("id")
                    account_name = best.get("name")
                    merchant_id = best.get("merchant_id__c") or best.get("Merchant_ID__c")
                    break
        except Exception:
            pass

    if not account_id:
        return _not_found()

    # Step 2: get live products for this account
    try:
        prod_result = await mcp_execute_query_fn(
            object_slug="product_per_company__c",
            query=f"""
                SELECT product__c, l30d_gmv__c, cfy_gmv__c, latest_txn_date__c
                FROM product_per_company__c
                WHERE Account__c = '{account_id}'
                LIMIT 50
            """,
        )
        records = prod_result.get("records", [])
        live_products = list({r.get("product__c") for r in records if r.get("product__c")})
        total_l30d_gmv = sum(
            float(r.get("l30d_gmv__c") or 0) for r in records
        )
        return {
            "found": True,
            "merchant_id": merchant_id,
            "account_name": account_name,
            "account_id": account_id,
            "live_products": live_products,
            "live_product_names": [PRODUCT_DISPLAY.get(p, p) for p in live_products],
            "l30d_gmv": round(total_l30d_gmv, 2) if total_l30d_gmv else None,
        }
    except Exception:
        return {
            "found": True,
            "merchant_id": merchant_id,
            "account_name": account_name,
            "account_id": account_id,
            "live_products": [],
            "live_product_names": [],
            "l30d_gmv": None,
        }


def _pick_best_account(records: list, domain: str) -> Optional[dict]:
    for r in records:
        website = (r.get("website") or r.get("Website") or "").lower()
        dom = (r.get("domain__c") or r.get("Domain__c") or "").lower()
        if domain in website or domain in dom:
            return r
    return records[0] if records else None


def _not_found() -> dict:
    return {
        "found": False,
        "merchant_id": None,
        "account_name": None,
        "account_id": None,
        "live_products": [],
        "live_product_names": [],
        "l30d_gmv": None,
    }
