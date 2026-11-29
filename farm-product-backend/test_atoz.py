"""
Comprehensive End-to-End Test Suite for Village Fresh Platform
Tests all core e-commerce, AI, and administrative features from A to Z:
1. Root & Health Check GET /
2. Multi-role Authentication (Admin, Customer, Delivery Partner)
3. Product Catalog (Categories, Featured, Popular, Search)
4. AI Chatbot (English & Tamil intent queries)
5. AI Product Recommendations (Personalized & Basket Mining)
6. AI Demand Forecasting (7-day projection & stockout alerts)
7. AI Smart Inventory & Food Waste Prevention (Health, perishability, rescue deals)
"""

import sys
import json
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_tests():
    print("=" * 60)
    print("VILLAGE FRESH - END-TO-END A-TO-Z VERIFICATION TEST SUITE")
    print("=" * 60)
    
    passed = 0
    failed = 0

    def assert_test(name, condition, details=""):
        nonlocal passed, failed
        if condition:
            passed += 1
            print(f"  [PASS] {name} {details}")
        else:
            failed += 1
            print(f"  [FAIL] {name} {details}")

    # 1. Root & Health
    r = client.get("/")
    assert_test("1. Root Endpoint GET /", r.status_code == 200, f"Status: {r.status_code}, Resp: {r.json().get('status')}")

    # 2. Authentication
    # 2a. Admin Login
    r = client.post("/api/admin/login", json={"email_or_phone": "admin@farm.com", "password": "adminpassword123"})
    assert_test("2a. Admin Login", r.status_code == 200, f"Status: {r.status_code}")
    admin_token = r.json().get("access_token") if r.status_code == 200 else None

    # 2b. Customer Login
    r = client.post("/api/customer/login", json={"phone": "9876543210", "password": "customer123"})
    assert_test("2b. Customer Login", r.status_code == 200, f"Status: {r.status_code}")
    cust_token = r.json().get("access_token") if r.status_code == 200 else None

    # 2c. Delivery Login
    r = client.post("/api/delivery/login", json={"phone": "9123456780", "password": "delivery123"})
    assert_test("2c. Delivery Partner Login", r.status_code == 200, f"Status: {r.status_code}")

    # 3. Product Catalog
    r = client.get("/api/products/categories")
    assert_test("3a. Fetch Categories", r.status_code == 200 and len(r.json()) > 0, f"Found {len(r.json()) if r.status_code == 200 else 0} categories")

    r = client.get("/api/products/featured")
    assert_test("3b. Fetch Featured Products", r.status_code == 200 and len(r.json()) > 0, f"Found {len(r.json()) if r.status_code == 200 else 0} products")

    r = client.get("/api/products/popular")
    assert_test("3c. Fetch Popular Products", r.status_code == 200 and len(r.json()) > 0, f"Found {len(r.json()) if r.status_code == 200 else 0} products")

    r = client.get("/api/products/search?q=milk")
    assert_test("3d. Product Search ('milk')", r.status_code == 200, f"Status: {r.status_code}")

    # 4. AI Chatbot
    # 4a. English query
    headers_cust = {"Authorization": f"Bearer {cust_token}"} if cust_token else {}
    r = client.post("/api/ai/chat", json={"message": "Do you have fresh milk?", "language": "en"}, headers=headers_cust)
    assert_test("4a. AI Chatbot (English)", r.status_code == 200 and len(r.json().get("reply", "")) > 10, f"Reply: {r.json().get('reply')[:40]}...")

    # 4b. Tamil query
    r = client.post("/api/ai/chat", json={"message": "பால் விலை என்ன?", "language": "ta"}, headers=headers_cust)
    assert_test("4b. AI Chatbot (Tamil)", r.status_code == 200 and len(r.json().get("reply", "")) > 5, f"Tamil Reply: {r.json().get('reply')[:30]}...")

    # 5. AI Recommendations
    r = client.get("/api/ai/recommendations/personalized", headers=headers_cust)
    assert_test("5a. Personalized Recommendations", r.status_code == 200, f"Status: {r.status_code}, Recs count: {len(r.json())}")

    r = client.get("/api/ai/recommendations/frequently-bought-together/1")
    assert_test("5b. Frequently Bought Together (Product 1)", r.status_code == 200, f"Status: {r.status_code}")

    # 6. AI Demand Forecasting
    headers_admin = {"Authorization": f"Bearer {admin_token}"} if admin_token else {}
    r = client.get("/api/ai/forecasting/overview", headers=headers_admin)
    assert_test("6a. Demand Forecasting Overview", r.status_code == 200, f"Pred Rev: ₹{r.json().get('total_predicted_revenue') if r.status_code==200 else 'N/A'}")

    r = client.get("/api/ai/forecasting/daily", headers=headers_admin)
    assert_test("6b. Demand Daily Trend (7 days)", r.status_code == 200 and len(r.json()) == 7, f"Days: {len(r.json()) if r.status_code==200 else 0}")

    # 7. AI Smart Inventory & Food Waste Prevention
    r = client.get("/api/ai/inventory/overview", headers=headers_admin)
    assert_test("7a. Inventory Health Overview", r.status_code == 200, f"Health Score: {r.json().get('inventory_health_score') if r.status_code==200 else 'N/A'}%")

    r = client.get("/api/ai/inventory/perishability", headers=headers_admin)
    assert_test("7b. Perishability Analysis", r.status_code == 200 and len(r.json()) > 0, f"Items analyzed: {len(r.json()) if r.status_code==200 else 0}")

    r = client.get("/api/ai/inventory/discounts", headers=headers_admin)
    assert_test("7c. Surplus Discount Engine", r.status_code == 200, f"Suggestions: {len(r.json()) if r.status_code==200 else 0}")

    r = client.get("/api/ai/inventory/rescue-deals")
    assert_test("7d. Public Farm Rescue Deals", r.status_code == 200, f"Deals active: {len(r.json()) if r.status_code==200 else 0}")

    print("=" * 60)
    print(f"TEST RESULTS SUMMARY: {passed} PASSED | {failed} FAILED")
    print("=" * 60)
    if failed > 0:
        sys.exit(1)

if __name__ == "__main__":
    run_tests()
