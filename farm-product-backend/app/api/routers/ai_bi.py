"""
AI Business Intelligence & Conversational Analytics Endpoints
------------------------------------------------------------
Provides:
- POST /api/ai/bi/query: Accepts natural language business questions and returns analytical charts & summaries
- GET /api/ai/bi/suggestions: Returns preset quick analytical prompt chips
- GET /api/ai/bi/quick-metrics: Returns real-time executive dashboard KPIs
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Admin
from app.schemas import BIQueryRequest, BIQueryResponse
from app.ai_services.bi_assistant import BusinessIntelligenceEngine
from app.auth_utils import jwt, JWTError, SECRET_KEY, ALGORITHM

router = APIRouter(prefix="/api/ai/bi", tags=["AI Business Intelligence"])

def resolve_admin_only(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """Ensures caller has valid Admin privileges."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Admin authorization token required")

    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        role = payload.get("role")
        admin_id = payload.get("admin_id")

        if role == "admin" or admin_id:
            admin = db.query(Admin).filter(Admin.admin_id == admin_id).first()
            if admin:
                return admin

        raise HTTPException(status_code=403, detail="Admin privileges required")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

@router.post("/query", response_model=BIQueryResponse)
def ask_business_intelligence(
    payload: BIQueryRequest,
    current_admin: Admin = Depends(resolve_admin_only),
    db: Session = Depends(get_db)
):
    """
    Translates admin natural language query into verified database aggregations.
    """
    engine = BusinessIntelligenceEngine(db)
    result = engine.query(payload.query)
    return result

@router.get("/suggestions")
def get_bi_suggestions(current_admin: Admin = Depends(resolve_admin_only)):
    """
    Returns curated business intelligence prompts for fast one-click analysis.
    """
    return {
        "suggestions": [
            {"label": "📊 Category Revenue Breakdown", "query": "Show me revenue by category and sales share"},
            {"label": "🏆 Top Selling Products", "query": "Which products are selling the most units and generating the highest sales?"},
            {"label": "📦 Order Fulfillment Funnel", "query": "What is the breakdown of order statuses and delivery rate?"},
            {"label": "💎 Top Customer Spend", "query": "Who are our highest value customers by total spend?"},
            {"label": "🚴 Delivery Fleet Metrics", "query": "Show delivery partner completed orders and active fleet"}
        ]
    }
