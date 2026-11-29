from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import RecommendedProductResponse
from app.ai_services.recommendation_engine import RecommendationEngine
from app.api.routers.ai_chatbot import resolve_optional_user

router = APIRouter(prefix="/api/ai/recommendations", tags=["AI Recommendations"])

@router.get("/personalized", response_model=List[RecommendedProductResponse])
def get_personalized_recommendations(
    limit: int = Query(6, ge=1, le=20),
    user_context = Depends(resolve_optional_user),
    db: Session = Depends(get_db)
):
    """
    Returns AI-personalized product recommendations for the authenticated customer.
    If the user is not logged in, returns a curated blend of popular & seasonal products.
    """
    customer, _ = user_context
    customer_id = customer.customer_id if customer else None

    engine = RecommendationEngine(db)
    recommendations = engine.get_personalized_recommendations(customer_id=customer_id, limit=limit)
    return recommendations

@router.get("/frequently-bought-together/{product_id}", response_model=List[RecommendedProductResponse])
def get_frequently_bought_together(
    product_id: int,
    limit: int = Query(4, ge=1, le=10),
    db: Session = Depends(get_db)
):
    """
    Returns products frequently purchased alongside the specified product using basket association analysis.
    """
    engine = RecommendationEngine(db)
    results = engine.get_frequently_bought_together(product_id=product_id, limit=limit)
    return results

@router.get("/similar/{product_id}", response_model=List[RecommendedProductResponse])
def get_similar_products(
    product_id: int,
    limit: int = Query(4, ge=1, le=10),
    db: Session = Depends(get_db)
):
    """
    Returns content-based similar products using multi-attribute cosine similarity.
    """
    engine = RecommendationEngine(db)
    results = engine.get_content_based_recommendations(product_id=product_id, limit=limit)
    return results
