from pydantic import BaseModel
from typing import Optional, Dict, List


class AnalyzeRequest(BaseModel):
    url: str


class CategoryScore(BaseModel):
    score: int
    max: int
    grade: str
    details: dict


class Recommendation(BaseModel):
    type: str           # "razorpay" | "general"
    priority: str       # "critical" | "high" | "medium" | "low"
    title: str
    description: str
    steps: List[str] = []           # numbered action steps
    code_snippet: Optional[str] = None  # copy-paste code block
    code_language: Optional[str] = None # "html" | "json" | "bash" | "nginx"
    cta: Optional[str] = None
    cta_url: Optional[str] = None
    icon: Optional[str] = None


class SuperleapData(BaseModel):
    found: bool
    merchant_id: Optional[str] = None
    account_name: Optional[str] = None
    live_products: List[str] = []
    live_product_names: List[str] = []
    l30d_gmv: Optional[float] = None


class AnalyzeResponse(BaseModel):
    url: str
    overall_score: int
    max_score: int
    grade: str
    categories: Dict[str, CategoryScore]
    payment_gateways: List[str]
    competitors: List[dict] = []
    aov_estimate: Optional[int] = None
    traffic_estimate: str
    superleap: Optional[SuperleapData] = None
    razorpay_recommendations: List[Recommendation]
    general_recommendations: List[Recommendation]
    meta: dict
    error: Optional[str] = None


# ── Chat / Session models ─────────────────────────────────────────────────────

class SessionStartRequest(BaseModel):
    url: str
    instagram: Optional[str] = None
    youtube: Optional[str] = None


class SessionStartResponse(BaseModel):
    session_id: str
    analysis: dict          # AnalyzeResponse serialised as dict
    social_profiles: dict
    brand: str
    competitor_insights: Optional[dict] = None


class ChatMessage(BaseModel):
    role: str               # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    session_id: str
    expert: str             # "gtm" | "brand" | "performance"
    message: str
    history: List[ChatMessage] = []


class CompetitorTactic(BaseModel):
    name: str
    url: str = ""
    strength: str = ""
    copy_tactics: List[str] = []


class CompetitorInsights(BaseModel):
    industry: str = ""
    competitors: List[CompetitorTactic] = []
    source: str = "none"
