"""
Unit tests for BrandLens backend analyzers and core logic.
Run with: pytest tests/ -v
"""
import asyncio
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from analyzer.seo import analyze_seo
from analyzer.payments import analyze_payments
from analyzer.trust import analyze_trust
from analyzer.social import _clean_handle, _format_num, _extract_pattern
from analyzer.competitor_insights import _empty as ci_empty
from models import (
    CategoryScore, Recommendation, SuperleapData,
    CompetitorInsights, CompetitorTactic,
)
from main import score_to_grade, overall_grade, normalize_url


# ── Helpers ───────────────────────────────────────────────────────────────────

def run(coro):
    return asyncio.get_event_loop().run_until_complete(coro)


# ── SEO analyzer ─────────────────────────────────────────────────────────────

class TestSEO:
    GOOD_HTML = """
    <html>
    <head>
      <title>Bewakoof — Trendy Casual Fashion for Men & Women India</title>
      <meta name="description" content="Shop trendy casual fashion at Bewakoof. T-shirts, hoodies and more for men and women. Free shipping above ₹499.">
      <script type="application/ld+json">{"@type":"Organization"}</script>
    </head>
    <body>
      <h1>New Arrivals</h1>
      <h2>Men</h2><h2>Women</h2>
      <img src="tee.jpg" alt="Blue printed t-shirt">
      <img src="hoodie.jpg" alt="Hoodie">
    </body>
    </html>
    """

    MINIMAL_HTML = "<html><body><p>Hello</p></body></html>"

    def test_good_html_scores_high(self):
        result = run(analyze_seo(self.GOOD_HTML, "https://bewakoof.com"))
        assert result["score"] >= 14, f"Expected ≥14, got {result['score']}"
        assert result["details"]["title"] is not None
        assert result["details"]["meta_description"] is not None

    def test_minimal_html_scores_low(self):
        result = run(analyze_seo(self.MINIMAL_HTML, "https://example.com"))
        assert result["score"] <= 5, f"Expected ≤5, got {result['score']}"
        assert result["details"]["title"] is None

    def test_title_length_scoring(self):
        # Optimal title 10–70 chars → 5 pts
        html_good = "<html><head><title>Short Optimal Title Here For Test</title></head></html>"
        res = run(analyze_seo(html_good, "https://x.com"))
        assert res["details"]["title_score"] == 5

        # Too short title → partial credit
        html_short = "<html><head><title>Hi</title></head></html>"
        res2 = run(analyze_seo(html_short, "https://x.com"))
        assert res2["details"]["title_score"] < 5

    def test_schema_detection(self):
        html = """<html><head>
        <script type="application/ld+json">{"@type":"Product","name":"Tee"}</script>
        </head></html>"""
        result = run(analyze_seo(html, "https://x.com"))
        assert result["details"]["schema_count"] >= 1

    def test_h1_single_gets_full_credit(self):
        html = "<html><body><h1>Only one h1</h1></body></html>"
        result = run(analyze_seo(html, "https://x.com"))
        assert result["details"]["h1_count"] == 1

    def test_returns_score_and_details_keys(self):
        result = run(analyze_seo(self.GOOD_HTML, "https://x.com"))
        assert "score" in result
        assert "details" in result
        assert isinstance(result["score"], int)
        assert 0 <= result["score"] <= 20


# ── Payments analyzer ────────────────────────────────────────────────────────

class TestPayments:
    RAZORPAY_HTML = """
    <html><head>
      <script src="https://checkout.razorpay.com/v1/checkout.js"></script>
    </head><body>
      <p>Price: ₹2,499</p>
      <p>UPI payment available</p>
    </body></html>
    """

    GOKWIK_HTML = """
    <html><head>
      <script src="https://cdn.gokwik.co/v4/kwik.js"></script>
    </head><body></body></html>
    """

    CASHFREE_HTML = """
    <html><head>
      <script src="https://sdk.cashfree.com/js/v3/cashfree.js"></script>
    </head><body></body></html>
    """

    NO_GATEWAY_HTML = "<html><body><p>Buy now!</p></body></html>"

    def test_detects_razorpay(self):
        result = run(analyze_payments(self.RAZORPAY_HTML, "https://x.com", True))
        assert "razorpay" in result["gateways"]

    def test_detects_gokwik_as_competitor(self):
        result = run(analyze_payments(self.GOKWIK_HTML, "https://x.com", True))
        comp_ids = [c["id"] for c in result.get("competitors", [])]
        assert "gokwik" in comp_ids

    def test_detects_cashfree_as_competitor(self):
        result = run(analyze_payments(self.CASHFREE_HTML, "https://x.com", True))
        comp_ids = [c["id"] for c in result.get("competitors", [])]
        assert "cashfree" in comp_ids

    def test_no_gateway_empty_list(self):
        result = run(analyze_payments(self.NO_GATEWAY_HTML, "https://x.com", True))
        assert result["gateways"] == []

    def test_https_adds_score(self):
        res_https = run(analyze_payments(self.NO_GATEWAY_HTML, "https://x.com", True))
        res_http  = run(analyze_payments(self.NO_GATEWAY_HTML, "http://x.com", False))
        assert res_https["score"] > res_http["score"]

    def test_aov_extraction(self):
        html = "<html><body><p>₹1,499</p><p>₹2,299</p><p>₹999</p></body></html>"
        result = run(analyze_payments(html, "https://x.com", True))
        # Should extract a median AOV in that range
        if result["aov_estimate"]:
            assert 500 <= result["aov_estimate"] <= 5000

    def test_aov_ignores_discount_percentages(self):
        # "10% off", "20% discount" should NOT be treated as prices
        html = "<html><body><p>10% off!</p><p>Save 20%</p></body></html>"
        result = run(analyze_payments(html, "https://x.com", True))
        # Should not extract 10 or 20 as AOV
        if result["aov_estimate"]:
            assert result["aov_estimate"] >= 199

    def test_upi_detection(self):
        html = "<html><body><p>Pay with UPI, BHIM or Google Pay</p></body></html>"
        result = run(analyze_payments(html, "https://x.com", True))
        assert result.get("has_upi") is True

    def test_returns_required_keys(self):
        result = run(analyze_payments(self.RAZORPAY_HTML, "https://x.com", True))
        for key in ("score", "gateways", "details", "competitors"):
            assert key in result, f"Missing key: {key}"


# ── Trust analyzer ───────────────────────────────────────────────────────────

class TestTrust:
    TRUSTED_HTML = """
    <html><body>
      <a href="/privacy-policy">Privacy Policy</a>
      <a href="/return-policy">Return Policy</a>
      <a href="/contact-us">Contact Us</a>
      <p>Email: support@brand.com | Phone: +91-9876543210</p>
      <div class="reviews">★★★★★ 4.8 (1,200 reviews)</div>
      <script async src="https://www.googletagmanager.com/gtm.js?id=GTM-XXXX"></script>
    </body></html>
    """

    BARE_HTML = "<html><body><h1>Welcome</h1></body></html>"

    def test_trusted_site_scores_high(self):
        result = run(analyze_trust(self.TRUSTED_HTML, "https://brand.com", True))
        assert result["score"] >= 10

    def test_bare_site_scores_low(self):
        result = run(analyze_trust(self.BARE_HTML, "https://x.com", False))
        assert result["score"] <= 5

    def test_privacy_policy_detected(self):
        result = run(analyze_trust(self.TRUSTED_HTML, "https://brand.com", True))
        assert result["details"]["has_privacy_policy"] is True

    def test_return_policy_detected(self):
        result = run(analyze_trust(self.TRUSTED_HTML, "https://brand.com", True))
        assert result["details"]["has_return_policy"] is True

    def test_https_flag(self):
        res_https = run(analyze_trust(self.BARE_HTML, "https://x.com", True))
        res_http  = run(analyze_trust(self.BARE_HTML, "http://x.com", False))
        assert res_https["details"]["is_https"] is True
        assert res_http["details"]["is_https"] is False

    def test_score_bounded(self):
        result = run(analyze_trust(self.TRUSTED_HTML, "https://brand.com", True))
        assert 0 <= result["score"] <= 15


# ── Social scraper helpers ────────────────────────────────────────────────────

class TestSocialHelpers:
    def test_clean_handle_strips_at(self):
        assert _clean_handle("@bewakoof") == "bewakoof"

    def test_clean_handle_strips_url(self):
        assert _clean_handle("https://www.instagram.com/bewakoof/") == "bewakoof"
        assert _clean_handle("https://www.youtube.com/@bewakoof") == "@bewakoof" or \
               _clean_handle("https://www.youtube.com/@bewakoof") == "bewakoof"

    def test_clean_handle_trailing_slash(self):
        assert _clean_handle("bewakoof/") == "bewakoof"

    def test_format_num_millions(self):
        assert _format_num(1_500_000) == "1.5M"

    def test_format_num_thousands(self):
        assert _format_num(42_000) == "42.0K"

    def test_format_num_small(self):
        assert _format_num(500) == "500"

    def test_format_num_none(self):
        assert _format_num(None) is None

    def test_format_num_string_with_commas(self):
        assert _format_num("1,500,000") == "1.5M"

    def test_extract_pattern_found(self):
        html = '"edge_followed_by":{"count":250000}'
        result = _extract_pattern(html, r'"edge_followed_by":\{"count":(\d+)\}')
        assert result == "250000"

    def test_extract_pattern_not_found(self):
        result = _extract_pattern("no match here", r'"edge_followed_by":\{"count":(\d+)\}')
        assert result is None


# ── Grade/score helpers ───────────────────────────────────────────────────────

class TestGradeHelpers:
    @pytest.mark.parametrize("score,max_score,expected", [
        (18, 20, "A"),
        (15, 20, "B"),
        (12, 20, "C"),
        (8,  20, "D"),
        (3,  20, "F"),
        (20, 20, "A"),
        (0,  20, "F"),
    ])
    def test_score_to_grade(self, score, max_score, expected):
        assert score_to_grade(score, max_score) == expected

    @pytest.mark.parametrize("score,max_score,expected", [
        (102, 120, "A"),   # 85%
        (84,  120, "B"),   # 70%
        (66,  120, "C"),   # 55%
        (42,  120, "D"),   # 35%
        (20,  120, "F"),
    ])
    def test_overall_grade(self, score, max_score, expected):
        assert overall_grade(score, max_score) == expected


# ── URL normalisation ─────────────────────────────────────────────────────────

class TestNormalizeURL:
    def test_adds_https(self):
        assert normalize_url("bewakoof.com") == "https://bewakoof.com"

    def test_preserves_https(self):
        assert normalize_url("https://bewakoof.com") == "https://bewakoof.com"

    def test_preserves_http(self):
        assert normalize_url("http://bewakoof.com") == "http://bewakoof.com"

    def test_strips_whitespace(self):
        assert normalize_url("  bewakoof.com  ") == "https://bewakoof.com"

    def test_with_path(self):
        assert normalize_url("bewakoof.com/men/t-shirts") == "https://bewakoof.com/men/t-shirts"


# ── Models ────────────────────────────────────────────────────────────────────

class TestModels:
    def test_category_score_fields(self):
        cat = CategoryScore(score=14, max=20, grade="B", details={"foo": "bar"})
        assert cat.score == 14
        assert cat.max == 20
        assert cat.grade == "B"

    def test_recommendation_defaults(self):
        rec = Recommendation(
            type="razorpay", priority="high",
            title="Add UPI", description="Enable UPI payments",
        )
        assert rec.steps == []
        assert rec.code_snippet is None
        assert rec.cta is None

    def test_superleap_data_defaults(self):
        sl = SuperleapData(found=False)
        assert sl.live_products == []
        assert sl.merchant_id is None

    def test_competitor_insights_empty(self):
        empty = ci_empty()
        assert empty["industry"] == ""
        assert empty["competitors"] == []
        assert empty["source"] == "none"

    def test_competitor_tactic_model(self):
        ct = CompetitorTactic(
            name="Plum Goodness",
            url="https://plumgoodness.com",
            strength="Vegan certified",
            copy_tactics=["Use ingredient transparency page"],
        )
        assert ct.name == "Plum Goodness"
        assert len(ct.copy_tactics) == 1


# ── Recommendations engine ────────────────────────────────────────────────────

class TestRecommendations:
    """Integration-level tests for the recommendations builder."""

    def _make_cats(self, overrides=None):
        base = {
            "seo":         CategoryScore(score=10, max=20, grade="C", details={}),
            "performance": CategoryScore(score=10, max=20, grade="C", details={}),
            "checkout":    CategoryScore(score=10, max=25, grade="D", details={}),
            "content":     CategoryScore(score=10, max=20, grade="C", details={}),
            "trust":       CategoryScore(score=8,  max=15, grade="C", details={}),
            "llm":         CategoryScore(score=8,  max=20, grade="D", details={}),
        }
        if overrides:
            base.update(overrides)
        return base

    def test_no_gateway_generates_onboarding_rec(self):
        from analyzer.recommendations import build_recommendations
        razorpay_recs, _ = build_recommendations(
            categories=self._make_cats(),
            gateways=[],
            aov_estimate=None,
            traffic_estimate="low",
            is_https=True,
            has_upi=False,
            has_international=False,
            has_cod=False,
            has_subscription=False,
            superleap_live_products=[],
            competitors=[],
        )
        titles = [r.title for r in razorpay_recs]
        assert any("Gateway" in t or "Razorpay" in t for t in titles), \
            f"Expected onboarding rec, got: {titles}"

    def test_gokwik_detected_gets_competitor_rec(self):
        from analyzer.recommendations import build_recommendations
        cats = self._make_cats()
        cats["checkout"] = CategoryScore(
            score=12, max=25, grade="C",
            details={"gateways_detected": [], "competitors": [{"id": "gokwik", "display": "GoKwik"}]}
        )
        razorpay_recs, _ = build_recommendations(
            categories=cats,
            gateways=[],
            aov_estimate=None,
            traffic_estimate="medium",
            is_https=True,
            has_upi=False,
            has_international=False,
            has_cod=False,
            has_subscription=False,
            superleap_live_products=[],
            competitors=[{"id": "gokwik", "display": "GoKwik"}],
        )
        titles = [r.title for r in razorpay_recs]
        assert any("GoKwik" in t or "Magic" in t or "Checkout" in t for t in titles), \
            f"Expected GoKwik/Magic rec, got: {titles}"

    def test_high_aov_generates_emi_rec(self):
        from analyzer.recommendations import build_recommendations
        razorpay_recs, _ = build_recommendations(
            categories=self._make_cats(),
            gateways=["razorpay"],
            aov_estimate=5000,
            traffic_estimate="medium",
            is_https=True,
            has_upi=True,
            has_international=False,
            has_cod=False,
            has_subscription=False,
            superleap_live_products=[],
            competitors=[],
        )
        titles = [r.title for r in razorpay_recs]
        assert any("EMI" in t or "emi" in t.lower() for t in titles), \
            f"Expected EMI rec for AOV 5000, got: {titles}"

    def test_razorpay_existing_no_onboarding_rec(self):
        from analyzer.recommendations import build_recommendations
        razorpay_recs, _ = build_recommendations(
            categories=self._make_cats(),
            gateways=["razorpay"],
            aov_estimate=1000,
            traffic_estimate="medium",
            is_https=True,
            has_upi=True,
            has_international=False,
            has_cod=False,
            has_subscription=False,
            superleap_live_products=[],
            competitors=[],
        )
        titles = [r.title for r in razorpay_recs]
        assert not any("Add Razorpay Payment Gateway" == t for t in titles), \
            f"Should NOT onboard existing Razorpay customer, got: {titles}"
