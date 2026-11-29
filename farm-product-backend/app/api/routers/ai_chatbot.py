import os
from typing import List, Optional
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy.orm import Session
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Graceful JWT import
try:
    from jose import jwt, JWTError
except ImportError:
    import jwt as pyjwt
    class JWTError(Exception):
        pass
    class PyJWTAdapter:
        @staticmethod
        def decode(token, key, algorithms=["HS256"]):
            try:
                return pyjwt.decode(token, key, algorithms=algorithms)
            except Exception as e:
                raise JWTError(str(e))
    jwt = PyJWTAdapter()

from app.database import get_db
from app.models import Customer, Admin, AiChatMessage
from app.schemas import ChatRequest, ChatResponse, ChatHistoryItem
from app.ai_services.chatbot_service import FarmChatbotService

SECRET_KEY = os.getenv("SECRET_KEY", "village_fresh_super_secure_jwt_secret_key_2026_antigravity")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

router = APIRouter(prefix="/api/ai", tags=["AI Services"])

def resolve_optional_user(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    """
    Extracts customer or admin from JWT if provided; returns (customer, admin).
    If no token or invalid, returns (None, None) gracefully.
    """
    if not authorization or not authorization.startswith("Bearer "):
        return None, None

    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        role = payload.get("role")
        admin_id = payload.get("admin_id")
        customer_id = payload.get("customer_id")

        if role == "admin" and admin_id:
            admin = db.query(Admin).filter(Admin.admin_id == admin_id).first()
            return None, admin
        if customer_id:
            customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
            return customer, None
    except Exception:
        pass

    return None, None

@router.post("/chat", response_model=ChatResponse)
def chat_with_farm_assistant(
    payload: ChatRequest,
    user_context = Depends(resolve_optional_user),
    db: Session = Depends(get_db)
):
    customer, admin = user_context
    service = FarmChatbotService(db)
    result = service.process_message(
        message=payload.message,
        conversation_id=payload.conversation_id,
        language_preference=payload.language or "auto",
        current_customer=customer,
        current_admin=admin
    )
    return result

@router.get("/chat/history", response_model=List[ChatHistoryItem])
def get_chat_history(
    conversation_id: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    records = db.query(AiChatMessage).filter(
        AiChatMessage.conversation_id == conversation_id
    ).order_by(AiChatMessage.created_at.asc()).limit(30).all()

    return [
        ChatHistoryItem(
            id=r.id,
            user_message=r.user_message,
            bot_response=r.bot_response,
            language=r.language,
            intent=r.intent,
            created_at=r.created_at.isoformat() if r.created_at else None
        )
        for r in records
    ]

@router.post("/chat/clear")
def clear_chat_history(
    conversation_id: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    deleted_count = db.query(AiChatMessage).filter(
        AiChatMessage.conversation_id == conversation_id
    ).delete()
    db.commit()
    return {"message": "Chat history cleared successfully", "deleted_turns": deleted_count}

@router.get("/chat/suggestions")
def get_quick_suggestions(language: str = Query("auto")):
    if language == "ta":
        return {
            "suggestions": [
                {"label": "🥛 பசும்பால் இருப்பு", "query": "பசும்பால் தற்போது இருப்பு உள்ளதா?"},
                {"label": "🍗 நாட்டுக்கோழி விலை", "query": "நாட்டுக்கோழி விலை என்ன?"},
                {"label": "📦 எனது ஆர்டர் நிலை", "query": "எனது ஆர்டரின் தற்போதைய நிலை என்ன?"},
                {"label": "🐟 புதிய மீன்கள்", "query": "இன்று என்னென்ன புதிய மீன்கள் உள்ளன?"}
            ]
        }
    return {
        "suggestions": [
            {"label": "🥛 Fresh Cow Milk", "query": "Is fresh cow milk currently in stock?"},
            {"label": "🍗 Country Chicken Rate", "query": "What is the price of country chicken?"},
            {"label": "📦 Track My Order", "query": "Where is my latest order?"},
            {"label": "🐟 Fresh Seafood", "query": "What fresh fish are available today?"}
        ]
    }
