from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    ForecastOverviewResponse,
    DailyForecastPoint,
    ProductForecastItem
)
from app.ai_services.demand_forecaster import DemandForecaster
from app.ai_services.data_seeder import seed_synthetic_order_history
from app.api.routers.ai_chatbot import resolve_optional_user

router = APIRouter(prefix="/api/ai/forecasting", tags=["AI Demand Forecasting"])

@router.get("/overview", response_model=ForecastOverviewResponse)
def get_forecasting_overview(db: Session = Depends(get_db)):
    """
    Returns aggregate 7-day predicted revenue, units, critical stockout alerts,
    and product-level demand projections for admin planning.
    """
    forecaster = DemandForecaster(db)
    return forecaster.get_forecast_overview()

@router.get("/daily", response_model=List[DailyForecastPoint])
def get_daily_demand_forecast(
    days: int = Query(7, ge=3, le=30),
    db: Session = Depends(get_db)
):
    """
    Returns time-series daily sales projections.
    """
    forecaster = DemandForecaster(db)
    return forecaster.get_daily_forecast(days_ahead=days)

@router.get("/products", response_model=List[ProductForecastItem])
def get_product_demand_ranking(db: Session = Depends(get_db)):
    """
    Returns product-level demand forecasts with stockout risk indicators and suggested restocking quantities.
    """
    forecaster = DemandForecaster(db)
    return forecaster.get_product_demand_ranking()

@router.post("/seed-history")
def seed_order_history(
    target_count: int = Query(35, ge=10, le=100),
    db: Session = Depends(get_db)
):
    """
    Admin utility to seed realistic 30-day historical transaction orders
    if transaction history is sparse, allowing forecasting models to train.
    """
    created = seed_synthetic_order_history(db, target_order_count=target_count)
    return {
        "message": f"Successfully seeded {created} historical orders",
        "orders_created": created
    }
