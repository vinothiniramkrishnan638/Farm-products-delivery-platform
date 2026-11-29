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
from app.api.routers.ai_routes import get_optimized_delivery_route, get_hub_info
from app.api.routers.ai_bi import ask_business_intelligence, get_bi_suggestions
from app.schemas import AdminLoginRequest, CustomerLogin, DeliveryLoginRequest, ChatRequest, BIQueryRequest
from app.models import Customer, Admin, DeliveryPartner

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

        # 7. Phase 6: AI Delivery Route Optimization
        deliv_user = db.query(DeliveryPartner).filter_by(mobile_number="9123456780").first()
        deliv_ctx = (deliv_user, None)

        hub_meta = get_hub_info()
        check("7a. Central Agro Dispatch Hub Coordinates", "latitude" in hub_meta and "name" in hub_meta, f"Hub: {hub_meta.get('name')} ({hub_meta.get('latitude')}, {hub_meta.get('longitude')})")

        route_plan = get_optimized_delivery_route(auth_ctx=deliv_ctx, db=db)
        stops_count = route_plan.total_stops if hasattr(route_plan, 'total_stops') else route_plan.get('total_stops', 0)
        opt_km = route_plan.optimized_distance_km if hasattr(route_plan, 'optimized_distance_km') else route_plan.get('optimized_distance_km', 0)
        saved_km = route_plan.distance_saved_km if hasattr(route_plan, 'distance_saved_km') else route_plan.get('distance_saved_km', 0)
        pct_saved = route_plan.percentage_distance_saved if hasattr(route_plan, 'percentage_distance_saved') else route_plan.get('percentage_distance_saved', 0)
        check("7b. 2-Opt TSP Route Optimization Solver", stops_count > 0, f"{stops_count} stops organized | {opt_km} km (Saved {saved_km} km / {pct_saved}%)")

        fuel_l = route_plan.fuel_saved_liters if hasattr(route_plan, 'fuel_saved_liters') else route_plan.get('fuel_saved_liters', 0)
        co2_kg = route_plan.co2_saved_kg if hasattr(route_plan, 'co2_saved_kg') else route_plan.get('co2_saved_kg', 0)
        check("7c. Green Logistics Metrics (Fuel & CO2)", fuel_l >= 0, f"Saved {fuel_l} Liters fuel | Avoided {co2_kg} kg CO2 emissions")

        first_stop = route_plan.stops[0] if hasattr(route_plan, 'stops') else route_plan.get('stops', [])[0]
        first_eta = first_stop.estimated_arrival if hasattr(first_stop, 'estimated_arrival') else first_stop.get('estimated_arrival')
        first_nav = first_stop.directions_url if hasattr(first_stop, 'directions_url') else first_stop.get('directions_url')
        check("7d. Turn-by-Turn Waypoints with Dynamic ETA", len(first_eta) > 0 and "google.com/maps" in first_nav, f"Stop #1 ETA: {first_eta} | Nav URL generated")

        # 8. Phase 7: AI Business Intelligence & Conversational Analytics
        bi_sugg = get_bi_suggestions(current_admin=adm_user)
        check("8a. BI Suggestion Prompts Feed", len(bi_sugg.get("suggestions", [])) >= 4, f"{len(bi_sugg.get('suggestions', []))} analytical query suggestions")

        bi_cat = ask_business_intelligence(BIQueryRequest(query="Show me revenue by category"), current_admin=adm_user, db=db)
        cat_labels = bi_cat.chart_data.labels if hasattr(bi_cat, 'chart_data') else bi_cat.get('chart_data', {}).get('labels', [])
        check("8b. Natural Language Category Revenue Query", len(cat_labels) > 0, f"{len(cat_labels)} category breakdown slices computed")

        bi_top = ask_business_intelligence(BIQueryRequest(query="Which products are selling the most units?"), current_admin=adm_user, db=db)
        top_summary = bi_top.summary if hasattr(bi_top, 'summary') else bi_top.get('summary', '')
        check("8c. Best Seller Product Analytics Query", len(top_summary) > 20, f"Synthesis: {top_summary[:45]}...")

        bi_funnel = ask_business_intelligence(BIQueryRequest(query="What is the order status funnel?"), current_admin=adm_user, db=db)
        funnel_rows = bi_funnel.table_data if hasattr(bi_funnel, 'table_data') else bi_funnel.get('table_data', [])
        check("8d. Order Fulfillment Funnel Query", len(funnel_rows) > 0, f"{len(funnel_rows)} order status stages analyzed")

        print("=" * 65)
        print(f"ALL TESTS COMPLETED: {passed} PASSED | {failed} FAILED")
        print("=" * 65)
        if failed > 0:
            sys.exit(1)

    finally:
        db.close()

if __name__ == "__main__":
    run()
