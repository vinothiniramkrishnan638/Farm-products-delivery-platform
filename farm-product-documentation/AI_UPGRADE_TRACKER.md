# Village Fresh – AI Upgrade Progress Tracker & Architecture Log

## Project Summary
* **Platform:** Village Fresh – AI-Powered Smart Agriculture Marketplace & Delivery Management System
* **Stack:** React 19 + Vite + Tailwind CSS | Python + FastAPI + Pydantic v2 | MySQL / SQLite | Scikit-learn + Gemini API
* **Repository Branch:** `feature/ai-upgrade`

---

## Module Status Dashboard

| Module | Feature Name | Priority | Status | APIs Added | Key Technologies |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1** | Project Hardening & Resilient Architecture | Foundation | **Completed** | Clean modular routers | python-dotenv, SQLite fallback, PyJWT |
| **Phase 2** | AI Farm Assistant Chatbot (Bilingual) | Priority 1 | **Completed** | `/api/ai/chat`, `/api/ai/chat/history`, `/api/ai/chat/clear`, `/api/ai/chat/suggestions` | Gemini API, RAG, Intent Detection, Tamil NLP |
| **Phase 3** | AI Product Recommendation System | Priority 1 | **Completed** | `/api/ai/recommendations/personalized`, `/api/ai/recommendations/frequently-bought-together/*`, `/api/ai/recommendations/similar/*` | Cosine Similarity, Basket Association Rules, Customer Affinity |
| **Phase 4** | AI Demand Forecasting | Priority 1 | **Completed** | `/api/ai/forecasting/overview`, `/api/ai/forecasting/daily`, `/api/ai/forecasting/products`, `/api/ai/forecasting/seed-history` | Time-Series Regression, Seasonality Factor, Stockout Risk Modeling |
| **Phase 5** | Smart Inventory & Food Waste Prediction | Priority 2 | **Completed** | `/api/ai/inventory/overview`, `/api/ai/inventory/perishability`, `/api/ai/inventory/discounts`, `/api/ai/inventory/rescue-deals` | Perishability Matrix, Days-of-Supply (DoS), Spoilage Risk Index, Dynamic Surplus Markdown Engine |
| **Phase 6** | AI Delivery Route Optimization | Priority 2 | **Completed** | `/api/ai/delivery/route-optimization`, `/api/ai/delivery/hub-info` | Regional Geocoding, Great-Circle Haversine, 2-Opt TSP Solver, Turn-by-Turn Waypoints |
| **Phase 7** | AI Business Intelligence Assistant | Priority 2 | **Completed** | `/api/ai/bi/query`, `/api/ai/bi/suggestions` | Natural Language Query (NLQ), Text-to-SQL, Safe Read-Only Execution, Interactive Chart Breakdown |
| **Phase 8** | Multilingual Voice Assistant & Production | Priority 3 | Not Started | — | Web Speech API, Cloud Deploy |

---

## Phase 1 & 2 Completed Specifications

### Files Created:
1. `farm-product-backend/.env` & `.env.example`: Secure environment configuration.
2. `farm-product-backend/app/ai_services/__init__.py`: AI services package root.
3. `farm-product-backend/app/ai_services/llm_client.py`: Multi-tier LLM wrapper with Gemini API support and graceful offline handling.
4. `farm-product-backend/app/ai_services/chatbot_service.py`: Domain-grounded RAG engine with language detection (Tamil/English), intent routing, and verified SQL data retrieval.
5. `farm-product-backend/app/api/routers/__init__.py`: Modular router package.
6. `farm-product-backend/app/api/routers/ai_chatbot.py`: FastAPI endpoints for conversational assistant.
7. `farm-product-frontend/src/api/aiApi.js`: Frontend Axios wrapper for AI endpoints.
8. `farm-product-frontend/src/components/chat/AiChatWidget.jsx`: Interactive, responsive floating chat assistant with language toggle (Auto/English/Tamil) and quick chips.
9. `farm-product-documentation/AI_UPGRADE_TRACKER.md`: Master upgrade documentation.

### Files Modified:
1. `farm-product-backend/app/database.py`: Added `python-dotenv` integration and automatic SQLite local development fallback when MySQL is offline.
2. `farm-product-backend/app/auth_utils.py`: Added support for both `python-jose` and `PyJWT` with environment-driven secret key.
3. `farm-product-backend/app/models.py`: Added `AiChatMessage` model for persistent conversation logging.
4. `farm-product-backend/app/schemas.py`: Added Pydantic schemas for `ChatRequest`, `ChatResponse`, and `ChatHistoryItem`.
5. `farm-product-backend/app/main.py`: Connected `ai_chatbot.router`, catalog auto-seeder, and resilient migration guards.
6. `farm-product-frontend/src/App.jsx`: Mounted `<AiChatWidget />` globally inside `BrowserRouter`.
7. `.gitignore`: Added `*.db` and `farm_delivery.db`.

### Database Changes:
* Added table: `ai_chat_messages` (`id`, `conversation_id`, `user_role`, `user_id`, `user_message`, `bot_response`, `language`, `intent`, `created_at`).
* Catalog auto-seeding for local SQLite development if database is freshly created.

### Security & Privacy Guardrails:
* Customer order details are accessible ONLY when the authenticated customer's own JWT token is provided. Cross-customer data leakage is strictly prevented.
* Zero hardcoded secrets in production code.
