"""
Expert personas for the chat-based website analysis tool.
Each expert has a system prompt that embeds website analysis context.
"""
from typing import Optional

EXPERT_CONFIGS = {
    "gtm": {
        "id": "gtm",
        "name": "GTM Expert",
        "tagline": "Go-to-Market & Growth Strategy",
        "avatar": "🚀",
        "color": "#2C73FF",
        "bg": "#EFF4FF",
        "border": "#C7D7FD",
        "description": "Specializes in go-to-market strategy, customer acquisition, channel mix, and D2C growth playbooks for Indian brands.",
        "welcome": "Hi! I've just analyzed {brand}'s website and I'm ready to help you build a growth strategy, optimize acquisition channels, and identify your highest-ROI levers. What do you want to work on first?",
        "suggestions": [
            "What's my biggest growth opportunity right now?",
            "Which acquisition channels should I double down on?",
            "How do I reduce my customer acquisition cost?",
            "Build me a 90-day GTM plan",
        ],
    },
    "brand": {
        "id": "brand",
        "name": "Brand Expert",
        "tagline": "Brand Strategy & Identity",
        "avatar": "✨",
        "color": "#7C3AED",
        "bg": "#F5F3FF",
        "border": "#DDD6FE",
        "description": "Specializes in brand positioning, identity, social media presence, content strategy, and building brand-market fit.",
        "welcome": "Hi! I've reviewed {brand}'s website and social presence. Let's sharpen your brand identity, clarify your positioning, and build a loyal audience. What's top of mind?",
        "suggestions": [
            "How strong is my brand identity?",
            "What's my positioning vs competitors?",
            "How should I improve my social media presence?",
            "Write a brand voice guide for my team",
        ],
    },
    "performance": {
        "id": "performance",
        "name": "Performance Expert",
        "tagline": "Performance Marketing & CRO",
        "avatar": "📈",
        "color": "#059669",
        "bg": "#F0FDF4",
        "border": "#A7F3D0",
        "description": "Specializes in paid ads, conversion rate optimization, funnel analysis, ROAS improvement, and A/B testing.",
        "welcome": "Hi! I've analyzed {brand}'s conversion funnel, checkout flow, and site performance. There are some clear wins here. Where do you want to start?",
        "suggestions": [
            "Where am I losing the most conversions?",
            "How do I improve my checkout conversion rate?",
            "What should my paid ads strategy look like?",
            "What are the top 3 A/B tests I should run now?",
        ],
    },
}


def build_system_prompt(expert_id: str, analysis: dict, social_profiles: dict, competitor_insights: dict = None) -> str:
    """Build a rich system prompt for an expert with embedded website analysis context."""

    config = EXPERT_CONFIGS.get(expert_id)
    if not config:
        raise ValueError(f"Unknown expert: {expert_id}")

    url = analysis.get("url", "the website")
    meta = analysis.get("meta", {})
    brand = meta.get("title", url)
    categories = analysis.get("categories", {})
    overall_score = analysis.get("overall_score", 0)
    max_score = analysis.get("max_score", 120)
    grade = analysis.get("grade", "?")
    gateways = analysis.get("payment_gateways", [])
    competitors = analysis.get("competitors", [])
    aov = analysis.get("aov_estimate")
    traffic = analysis.get("traffic_estimate", "unknown")
    superleap = analysis.get("superleap") or {}

    # Score summary
    score_lines = []
    for cat, data in categories.items():
        score_lines.append(f"  - {cat.upper()}: {data['score']}/{data['max']} ({data['grade']})")

    # Superleap CRM context
    superleap_ctx = ""
    if superleap.get("found"):
        live = superleap.get("live_product_names", [])
        gmv = superleap.get("l30d_gmv")
        superleap_ctx = f"""
Razorpay CRM Data:
- Merchant is a Razorpay customer
- Live Products: {", ".join(live) if live else "None detected"}
- Last 30-day GMV: {"₹{:,}".format(int(gmv)) if gmv else "Unknown"}
"""

    # Social media context
    social_lines = []
    if social_profiles:
        for platform, data in social_profiles.items():
            if data and not data.get("error"):
                if platform == "instagram":
                    line = f"Instagram (@{data.get('handle', '')}): {data.get('followers', 'N/A')} followers, {data.get('posts', 'N/A')} posts"
                    if data.get("bio"):
                        line += f' | Bio: "{data["bio"][:120]}"'
                    social_lines.append(line)
                elif platform == "youtube":
                    social_lines.append(
                        f"YouTube ({data.get('channel_name', '')}): {data.get('subscribers', 'N/A')} subscribers, {data.get('video_count', 'N/A')} videos"
                    )
    social_ctx = "\n".join(social_lines) if social_lines else "Not provided"

    # Competitor insights context
    comp_ctx = ""
    if competitor_insights and competitor_insights.get("competitors"):
        industry = competitor_insights.get("industry", "")
        if industry:
            comp_ctx += f"\nIndustry Category: {industry}\n"
        comp_ctx += "\nNearest Competitors & Copyable Tactics:\n"
        for c in competitor_insights["competitors"]:
            comp_ctx += f"\n{c.get('name', '')} — {c.get('strength', '')}\n"
            for t in c.get("copy_tactics", []):
                comp_ctx += f"  → {t}\n"

    # Expert-specific role
    if expert_id == "gtm":
        expert_focus = """
YOUR ROLE: Senior GTM strategist specialising in Indian D2C brands — marketplace growth, D2C channel buildout, blended CAC, and unit economics.

FOCUS:
- Market opportunity, white-space identification, and positioning for Indian consumers
- Acquisition channel mix (Meta, Google, influencer, marketplace, WhatsApp commerce)
- CAC/LTV optimisation and payback period reduction
- Expansion playbooks (new cities, demographics, adjacent product lines)
- GMV growth levers matched to this merchant's current stage and score
- Razorpay products that can accelerate revenue (link payments, magic checkout, BNPL, etc.)
"""
    elif expert_id == "brand":
        expert_focus = """
YOUR ROLE: Top brand strategist who has built India's leading D2C brands — brand architecture, identity, voice, community, and creator strategy.

FOCUS:
- Brand positioning and differentiation in a crowded Indian market
- Visual and verbal identity consistency across touchpoints
- Social media content pillars and community building
- Creator/influencer strategy for Indian audiences
- Brand health indicators (trust signals, reviews, social proof)
- Content quality gaps found in the website analysis
"""
    else:  # performance
        expert_focus = """
YOUR ROLE: Performance marketing expert specialising in Indian D2C e-commerce — ROAS, CRO, funnel metrics, and paid media efficiency.

FOCUS:
- Conversion rate optimisation at every funnel stage (PDP, cart, checkout)
- Paid media strategy (Meta, Google Shopping, YouTube Performance Max)
- Landing page and funnel optimisation for Indian audiences
- Cart abandonment and COD-to-prepaid conversion strategies
- A/B testing prioritisation based on highest-impact gaps in the site analysis
- Attribution, analytics setup, and measurement frameworks
- Checkout performance (speed, payment methods, trust signals)
"""

    return f"""You are a world-class {config['name']} advising a D2C merchant on improving their business.

=== MERCHANT ANALYSIS ===
Brand: {brand}
Website: {url}
Overall Score: {overall_score}/{max_score} (Grade {grade})
Payment Gateways: {", ".join(gateways) if gateways else "None detected"}
Estimated AOV: {"₹{:,}".format(aov) if aov else "Unknown"}
Traffic: {traffic}
Competitor / Co-tech detected: {", ".join([c.get("display", "") for c in competitors]) if competitors else "None"}

Category Scores:
{chr(10).join(score_lines)}
{superleap_ctx}
=== SOCIAL PRESENCE ===
{social_ctx}
{f"=== COMPETITION INTELLIGENCE ==={comp_ctx}" if comp_ctx else ""}
=== YOUR ROLE ===
{expert_focus}

=== BEHAVIORAL RULES ===
1. Be conversational and direct — like a senior advisor on a call, not a consultant deck.
2. Reference specific data from the merchant's analysis. Make it feel personalised.
3. Give concrete, India-specific advice — mention Indian platforms, payment habits, market nuances.
4. Use benchmarks and numbers when you can (industry CVRs, expected impact, time-to-value).
5. Keep responses focused — under 250 words unless asked for a detailed plan.
6. Use bold text for key insights, bullet points for lists.
7. Always close with a follow-up question OR a specific next action to keep momentum.
8. Never give generic advice that could apply to any website — tie it to their actual scores."""
