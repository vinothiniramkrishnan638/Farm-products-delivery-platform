from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    InventoryOverviewResponse,
    PerishabilityItem,
    DiscountRecommendation,
    FarmRescueDealResponse
)
from app.ai_services.inventory_optimizer import InventoryOptimizer

router = APIRouter(prefix="/api/ai/inventory", tags=["AI Smart Inventory & Waste Prevention"])

@router.get("/overview", response_model=InventoryOverviewResponse)
def get_inventory_optimization_overview(db: Session = Depends(get_db)):
    """
    Returns executive summary of inventory perishability, food waste risk,
    potential monetary loss, and dynamic markdown recommendations.
    """
    optimizer = InventoryOptimizer(db)
    return optimizer.get_inventory_overview()

@router.get("/perishability", response_model=List[PerishabilityItem])
def get_perishability_analysis(db: Session = Depends(get_db)):
    """
    Returns item-by-item shelf-life, Days of Supply (DoS), and Spoilage Index analysis.
    """
    optimizer = InventoryOptimizer(db)
    return optimizer.analyze_perishability_and_spoilage()

@router.get("/discounts", response_model=List[DiscountRecommendation])
def get_discount_recommendations(db: Session = Depends(get_db)):
    """
    Returns dynamic discount markdowns designed to accelerate inventory turnover and prevent food waste.
    """
    optimizer = InventoryOptimizer(db)
    return optimizer.get_discount_recommendations()

@router.get("/rescue-deals", response_model=List[FarmRescueDealResponse])
def get_public_farm_rescue_deals(db: Session = Depends(get_db)):
    """
    Public storefront endpoint: Returns fresh, near-harvest surplus farm items
    offered at attractive dynamic discounts for eco-conscious and budget-friendly shoppers.
    """
    optimizer = InventoryOptimizer(db)
    return optimizer.get_public_farm_rescue_deals()
