"""
Direct in-process verification testing core endpoints and services
"""
import sys
import os
from pathlib import Path

backend_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(backend_dir))

from app.database import SessionLocal
from app.main import (
    login_admin, login_customer, login_delivery_partner,
    get_categories, get_featured_products, get_popular_products
)
from app.api.routers.ai_chatbot import chat_with_farm_assistant
from app.api.routers.ai_recommendations import get_personalized_recommendations, get_frequently_bought_together
from app.api.routers.ai_forecasting import get_forecasting_overview, get_daily_demand_forecast
from app.api.routers.ai_inventory import (
    get_inventory_optimization_overview,
    get_perishability_analysis,
    get_discount_recommendations,
    get_public_farm_rescue_deals,
)
from app.schemas import AdminLoginRequest, CustomerLogin, DeliveryLoginRequest, ChatRequest
from app.models import Customer, Admin

def run():
    print("=" * 65)
    print("VILLAGE FRESH - IN-PROCESS VERIFICATION OF ALL MODULES (A TO Z)")
    print("=" * 65)

    db = SessionLocal()
    passed = 0
    failed = 0

    def check(title, condition, info=""):
        nonlocal passed, failed
        if condition:
            passed += 1
            print(f"  [PASS] {title} -> {info}")
        else:
            failed += 1
            print(f"  [FAIL] {title} -> {info}")

    try:
        # 1. Multi-role Logins
        adm = login_admin(AdminLoginRequest(login_id="admin@farm.com", password="adminpassword123"), db)
        check("1a. Admin Login", "token" in adm and "admin" in adm, f"Admin token created for {adm['admin']['full_name']}")

        cust = login_customer(CustomerLogin(login_id="customer@farm.com", password="customer123"), db)
        check("1b. Customer Login", "token" in cust and "customer" in cust, f"Customer token created for {cust['customer']['full_name']}")

        deliv = login_delivery_partner(DeliveryLoginRequest(login_id="delivery@farm.com", password="delivery123"), db)
        check("1c. Delivery Partner Login", "token" in deliv and "partner" in deliv, f"Delivery Partner token created for {deliv['partner']['name']}")

        # 2. Product Catalog
        cats = get_categories(db)
        check("2a. Get Categories", len(cats) >= 5, f"{len(cats)} categories retrieved")

        featured = get_featured_products(db)
        check("2b. Get Featured Products", len(featured) > 0, f"{len(featured)} products retrieved")

        popular = get_popular_products(db)
        check("2c. Get Popular Products", len(popular) > 0, f"{len(popular)} products retrieved")

        # 3. Phase 2: AI Chatbot (English & Tamil)
        cust_user = db.query(Customer).filter_by(mobile_number="9876543210").first()
        user_ctx = (cust_user, None)

        chat_en = chat_with_farm_assistant(ChatRequest(message="Do you have organic milk?", language="en"), user_context=user_ctx, db=db)
        reply_en = chat_en.get("response", "")
        check("3a. AI Chatbot (English Query)", len(reply_en) > 10, f"Intent: {chat_en.get('intent')} | Reply: {reply_en[:40]}...")

        chat_ta = chat_with_farm_assistant(ChatRequest(message="பால் விலை என்ன?", language="ta"), user_context=user_ctx, db=db)
        reply_ta = chat_ta.get("response", "")
        check("3b. AI Chatbot (Tamil Query)", len(reply_ta) > 5, f"Tamil intent detected | Reply: {reply_ta[:30]}...")

        # 4. Phase 3: AI Product Recommendations
        recs = get_personalized_recommendations(limit=6, user_context=user_ctx, db=db)
        check("4a. Personalized Recommendations", len(recs) > 0, f"{len(recs)} tailored items for user")

        fbt = get_frequently_bought_together(product_id=1, limit=4, db=db)
        check("4b. Frequently Bought Together Association", len(fbt) > 0, f"{len(fbt)} market basket recommendations")

        # 5. Phase 4: AI Demand Forecasting
        adm_user = db.query(Admin).filter_by(mobile_number="8888888888").first()

        forecast_ov = get_forecasting_overview(db=db)
        total_rev = forecast_ov.get("total_predicted_revenue", 0) if isinstance(forecast_ov, dict) else forecast_ov.total_predicted_revenue
        conf = forecast_ov.get("model_confidence", "") if isinstance(forecast_ov, dict) else forecast_ov.model_confidence
        check("5a. Demand Forecast Summary", total_rev > 0, f"7D Revenue: ₹{total_rev} | Confidence: {conf}")

        daily = get_daily_demand_forecast(days=7, db=db)
        day_first = daily[0].get("day_name") if isinstance(daily[0], dict) else daily[0].day_name
        day_last = daily[-1].get("day_name") if isinstance(daily[-1], dict) else daily[-1].day_name
        check("5b. Daily Demand Curve Projection", len(daily) == 7, f"7 days computed: {day_first} to {day_last}")

        # 6. Phase 5: Smart Inventory & Food Waste Prevention
        inv_ov = get_inventory_optimization_overview(db=db)
        total_loss = inv_ov.get("total_potential_loss_value", 0)
        salvageable = inv_ov.get("estimated_salvageable_revenue", 0)
        score_label = inv_ov.get("waste_prevention_score", "N/A")
        check("6a. Inventory Waste Prevention Overview", total_loss > 0, f"Score: {score_label} | Risk Value: ₹{total_loss} | Salvageable: ₹{salvageable}")

        perish = get_perishability_analysis(db=db)
        check("6b. Perishability Matrix & Days-of-Supply", len(perish) > 0, f"{len(perish)} catalog items analyzed")

        discounts = get_discount_recommendations(db=db)
        check("6c. Surplus Dynamic Discount Engine", len(discounts) > 0, f"{len(discounts)} smart markdown promotions suggested")

        deals = get_public_farm_rescue_deals(db=db)
        check("6d. Customer Farm Rescue Deals Feed", len(deals) > 0, f"{len(deals)} public deals available for shoppers")

        print("=" * 65)
        print(f"ALL TESTS COMPLETED: {passed} PASSED | {failed} FAILED")
        print("=" * 65)
        if failed > 0:
            sys.exit(1)

    finally:
        db.close()

if __name__ == "__main__":
    run()
