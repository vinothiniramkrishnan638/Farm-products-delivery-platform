import re
import uuid
from typing import Optional, Tuple, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from app.models import Product, Category, Order, OrderItem, OrderStatusHistory, Customer, Admin, AiChatMessage
from app.ai_services.llm_client import LLMClient

TAMIL_CHAR_PATTERN = re.compile(r"[\u0B80-\u0BFF]")

def detect_language(text: str) -> str:
    """Detect whether user query is in Tamil or English."""
    if TAMIL_CHAR_PATTERN.search(text):
        return "ta"
    tamil_transliterated = ["vanakkam", "eppadi", "paal", "meen", "muttai", "vilai", "enna", "iruka"]
    words = text.lower().split()
    if any(w in words for w in tamil_transliterated):
        return "ta"
    return "en"

class FarmChatbotService:
    def __init__(self, db: Session):
        self.db = db
        self.llm = LLMClient()

    def process_message(
        self,
        message: str,
        conversation_id: Optional[str] = None,
        language_preference: str = "auto",
        current_customer: Optional[Customer] = None,
        current_admin: Optional[Admin] = None
    ) -> Dict[str, Any]:
        """
        Main entry point for processing customer or admin queries.
        """
        conv_id = conversation_id or str(uuid.uuid4())[:8]
        cleaned_msg = message.strip()
        lang = detect_language(cleaned_msg) if language_preference == "auto" else language_preference

        # Step 1: Detect User Intent & Gather Verified DB Context
        intent, context_data, verified_facts = self._gather_context(
            cleaned_msg, current_customer, current_admin, lang
        )

        # Step 2: Generate Response (LLM with Verified Context OR Rule-Based Fallback)
        response_text = None
        if self.llm.is_configured():
            system_prompt = self._build_system_prompt(lang, current_customer, current_admin)
            user_prompt = f"VERIFIED SYSTEM DATA:\n{verified_facts}\n\nUSER QUESTION:\n{cleaned_msg}"
            response_text = self.llm.generate_response(system_prompt, user_prompt)

        if not response_text:
            response_text = self._build_fallback_response(
                intent, cleaned_msg, context_data, lang, current_customer, current_admin
            )

        # Step 3: Determine Suggested Actions
        suggested_actions = self._build_suggested_actions(intent, lang, context_data)

        # Step 4: Persist Conversation Log to Database
        try:
            user_role = "admin" if current_admin else ("customer" if current_customer else "guest")
            user_id = current_admin.admin_id if current_admin else (current_customer.customer_id if current_customer else None)
            
            chat_record = AiChatMessage(
                conversation_id=conv_id,
                user_role=user_role,
                user_id=user_id,
                user_message=cleaned_msg,
                bot_response=response_text,
                language=lang,
                intent=intent
            )
            self.db.add(chat_record)
            self.db.commit()
        except Exception as e:
            self.db.rollback()

        return {
            "response": response_text,
            "conversation_id": conv_id,
            "language": lang,
            "intent": intent,
            "suggested_actions": suggested_actions,
            "context_data": context_data
        }

    def _gather_context(
        self,
        msg: str,
        customer: Optional[Customer],
        admin: Optional[Admin],
        lang: str
    ) -> Tuple[str, Dict[str, Any], str]:
        """
        Retrieves real database records relevant to the query to prevent LLM hallucinations.
        """
        lower = msg.lower()
        context_data = {}
        facts = []

        # Intent: Admin Analytics & Summaries
        if admin and any(k in lower for k in ["sales", "revenue", "order", "summary", "pending", "stock", "report", "வருவாய்", "விற்பனை"]):
            total_orders = self.db.query(func.count(Order.order_id)).scalar() or 0
            pending_orders = self.db.query(func.count(Order.order_id)).filter(Order.order_status == "Pending").scalar() or 0
            delivered_orders = self.db.query(func.count(Order.order_id)).filter(Order.order_status == "Delivered").scalar() or 0
            total_rev = self.db.query(func.sum(Order.total_amount)).filter(Order.order_status == "Delivered").scalar() or 0.0
            low_stock_products = self.db.query(Product).filter(Product.stock <= 10, Product.status == "active").all()
            
            context_data["admin_stats"] = {
                "total_orders": total_orders,
                "pending_orders": pending_orders,
                "delivered_orders": delivered_orders,
                "total_revenue": float(total_rev),
                "low_stock_count": len(low_stock_products)
            }
            facts.append(
                f"Admin Dashboard Stats: Total Orders={total_orders}, Pending Orders={pending_orders}, "
                f"Delivered Orders={delivered_orders}, Delivered Revenue=₹{total_rev:.2f}, Low Stock Items Count={len(low_stock_products)}."
            )
            return "admin_metrics", context_data, "\n".join(facts)

        # Intent: Specific Order Tracking (e.g., ORD001 or "my order")
        order_match = re.search(r"\b(ORD\d{3,})\b", msg.upper())
        if order_match or any(k in lower for k in ["my order", "track", "delivery status", "order status", "ஆர்டர்", "டெலிவரி"]):
            if not customer:
                facts.append("User is not logged in. Tell them to log in to see personal order details.")
                return "auth_required_order", context_data, "\n".join(facts)

            target_order = None
            if order_match:
                searched_order_id = order_match.group(1)
                target_order = self.db.query(Order).filter(
                    Order.order_id == searched_order_id,
                    Order.customer_id == customer.customer_id
                ).first()
            else:
                target_order = self.db.query(Order).filter(
                    Order.customer_id == customer.customer_id
                ).order_by(Order.created_at.desc()).first()

            if target_order:
                items_summary = [f"{it.quantity}x {it.product.product_name}" for it in target_order.items]
                context_data["order"] = {
                    "order_id": target_order.order_id,
                    "status": target_order.order_status,
                    "total": float(target_order.total_amount),
                    "delivery_partner": target_order.delivery_partner_name or "Not assigned yet",
                    "estimated_time": target_order.estimated_delivery_time or "Standard 2-4 hours",
                    "items": items_summary
                }
                facts.append(
                    f"Customer Order {target_order.order_id}: Status={target_order.order_status}, "
                    f"Total=₹{target_order.total_amount}, Partner={target_order.delivery_partner_name or 'Unassigned'}, "
                    f"Est Delivery Time={target_order.estimated_delivery_time or '2-4 hours'}, Items={', '.join(items_summary)}."
                )
                return "order_tracking", context_data, "\n".join(facts)
            else:
                facts.append("No active orders found for this customer.")
                return "order_not_found", context_data, "\n".join(facts)

        # Intent: Product Search & Pricing Inquiry
        keywords = [
            "milk", "goat", "chicken", "egg", "fish", "prawn", "crab", "meat", "cow", "sardine", "rohu",
            "பால்", "ஆடு", "கோழி", "முட்டை", "மீன்", "இறால்", "நண்டு", "விலை", "price", "stock", "rate"
        ]
        is_product_query = any(k in lower for k in keywords)

        if is_product_query or len(msg.split()) <= 4:
            search_tokens = [w for w in re.findall(r"\w+", lower) if len(w) > 2]
            filters = []
            for t in search_tokens:
                filters.append(Product.product_name.ilike(f"%{t}%"))
                filters.append(Product.description.ilike(f"%{t}%"))

            products = []
            if filters:
                products = self.db.query(Product).filter(
                    Product.status == "active",
                    or_(*filters)
                ).limit(5).all()

            if not products and is_product_query:
                # Fallback to all active products
                products = self.db.query(Product).filter(Product.status == "active").limit(5).all()

            if products:
                prod_list = []
                for p in products:
                    prod_info = {
                        "id": p.id,
                        "name": p.product_name,
                        "price": float(p.price),
                        "unit": p.unit,
                        "stock": p.stock,
                        "is_available": p.stock > 0
                    }
                    prod_list.append(prod_info)
                    facts.append(
                        f"Product: {p.product_name} | Price: ₹{p.price} per {p.unit} | Stock: {p.stock} ({'In Stock' if p.stock > 0 else 'Out of Stock'})"
                    )
                context_data["products"] = prod_list
                return "product_inquiry", context_data, "\n".join(facts)

        # General Greetings / FAQ
        if any(w in lower for w in ["hi", "hello", "hey", "vanakkam", "வணக்கம்", "காலை வணக்கம்"]):
            facts.append("User is greeting the assistant.")
            return "greeting", context_data, "\n".join(facts)

        facts.append("General inquiry regarding Village Fresh farm products, organic delivery, or farm-to-table service.")
        return "general", context_data, "\n".join(facts)

    def _build_system_prompt(self, lang: str, customer: Optional[Customer], admin: Optional[Admin]) -> str:
        role_desc = "Customer" if customer else ("Administrator" if admin else "Guest User")
        lang_instruction = (
            "You MUST respond in polite, clear Tamil (தமிழ்)."
            if lang == "ta"
            else "You MUST respond in clean, polite English."
        )

        return (
            f"You are the Village Fresh AI Farm Assistant, an expert agricultural marketplace assistant for a farm products delivery platform. "
            f"You are interacting with a {role_desc}. "
            f"{lang_instruction} "
            f"CRITICAL RULES:\n"
            f"1. Use ONLY the verified data provided. Never invent product prices, stock, or order numbers.\n"
            f"2. Keep your answers concise, warm, helpful, and natural.\n"
            f"3. Explain freshness benefits of direct village farm products (unadulterated milk, fresh country chicken, daily catch fish).\n"
            f"4. If answering in Tamil, use natural everyday Tamil script."
        )

    def _build_fallback_response(
        self,
        intent: str,
        msg: str,
        data: Dict[str, Any],
        lang: str,
        customer: Optional[Customer],
        admin: Optional[Admin]
    ) -> str:
        """
        High-quality bilingual rule-based response generator when LLM is unavailable.
        """
        is_ta = (lang == "ta")

        if intent == "greeting":
            if is_ta:
                return "வணக்கம்! வில்லேஜ் பிரெஷ் (Village Fresh) பண்ணை உதவி மையத்திற்கு தங்களை வரவேற்கிறோம். இன்று உங்களுக்கு எந்த பண்ணைப் பொருள் தேவைப்படுகிறது? (பசும்பால், நாட்டுக்கோழி, மீன், முட்டை அல்லது ஆர்டர் நிலை?)"
            return "Hello and welcome to Village Fresh! 🌾 I am your AI Farm Assistant. How can I assist you today? Looking for fresh cow milk, country chicken, seafood, or tracking an order?"

        if intent == "admin_metrics":
            st = data.get("admin_stats", {})
            if is_ta:
                return (
                    f"📊 நிர்வாக சுருக்கம் (Admin Overview):\n"
                    f"• மொத்த ஆர்டர்கள்: {st.get('total_orders')}\n"
                    f"• நிலுவையில் உள்ளவை (Pending): {st.get('pending_orders')}\n"
                    f"• வெற்றிகரமாக டெலிவரி செய்யப்பட்டவை: {st.get('delivered_orders')}\n"
                    f"• மொத்த வருவாய்: ₹{st.get('total_revenue', 0.0):.2f}\n"
                    f"• குறைந்த இருப்பு உள்ள பொருட்கள் (Low Stock): {st.get('low_stock_count')} பொருட்கள்."
                )
            return (
                f"📊 Admin Operations Summary:\n"
                f"• Total Orders: {st.get('total_orders')}\n"
                f"• Pending Orders: {st.get('pending_orders')}\n"
                f"• Delivered Orders: {st.get('delivered_orders')}\n"
                f"• Total Delivered Revenue: ₹{st.get('total_revenue', 0.0):.2f}\n"
                f"• Low Stock Items Alert: {st.get('low_stock_count')} items need restocking."
            )

        if intent == "order_tracking":
            ord_info = data.get("order", {})
            if is_ta:
                return (
                    f"📦 உங்கள் ஆர்டர் தகவல் ({ord_info.get('order_id')}):\n"
                    f"• தற்போதைய நிலை: **{ord_info.get('status')}**\n"
                    f"• மொத்தத் தொகை: ₹{ord_info.get('total')}\n"
                    f"• டெலிவரி பார்ட்னர்: {ord_info.get('delivery_partner')}\n"
                    f"• எதிர்பார்க்கப்படும் நேரம்: {ord_info.get('estimated_time')}\n"
                    f"பொருட்கள்: {', '.join(ord_info.get('items', []))}."
                )
            return (
                f"📦 Order Status for {ord_info.get('order_id')}:\n"
                f"• Current Status: **{ord_info.get('status')}**\n"
                f"• Total Amount: ₹{ord_info.get('total')}\n"
                f"• Delivery Partner: {ord_info.get('delivery_partner')}\n"
                f"• Estimated Delivery: {ord_info.get('estimated_time')}\n"
                f"Items: {', '.join(ord_info.get('items', []))}."
            )

        if intent == "auth_required_order":
            if is_ta:
                return "உங்கள் ஆர்டர் விவரங்களை அறிய தயவுசெய்து உங்கள் வாடிக்கையாளர் கணக்கில் லாகின் (Login) செய்யவும்."
            return "Please log in to your customer account to check your real-time order status and delivery updates."

        if intent == "order_not_found":
            if is_ta:
                return "மன்னிக்கவும், உங்கள் கணக்கில் தற்போதைய ஆர்டர்கள் எதுவும் காணப்படவில்லை. புதிய பண்ணைப் பொருட்களை ஆர்டர் செய்ய விரும்புகிறீர்களா?"
            return "We could not find any active orders under your account. Would you like to explore our fresh farm catalog?"

        if intent == "product_inquiry":
            prods = data.get("products", [])
            if prods:
                if is_ta:
                    lines = ["🌿 எங்கள் பண்ணையில் தற்போது கிடைக்கும் புதிய பொருட்கள்:"]
                    for p in prods:
                        avail = "இருப்பு உள்ளது" if p["is_available"] else "தற்போது முடிந்துவிட்டது"
                        lines.append(f"• **{p['name']}** - ₹{p['price']:.2f} / {p['unit']} ({avail})")
                    lines.append("\nநீங்கள் விரும்பிய பொருளை நேரடியாக கார்ட்டில் சேர்க்கலாம்!")
                    return "\n".join(lines)
                else:
                    lines = ["🌿 Here are the fresh farm products currently available:"]
                    for p in prods:
                        avail = "In Stock" if p["is_available"] else "Out of Stock"
                        lines.append(f"• **{p['name']}** - ₹{p['price']:.2f} per {p['unit']} ({avail})")
                    lines.append("\nYou can add these straight to your cart or ask for specific details!")
                    return "\n".join(lines)

        # General answer
        if is_ta:
            return (
                "வில்லேஜ் பிரெஷ் (Village Fresh) பண்ணை தளம் மூலம் கிராமத்து தூய பசும்பால், நாட்டுக்கோழி, கடல் மற்றும் நன்னீர் மீன்கள் நேரடியாக உங்கள் இல்லத்திற்கே விரைவாக டெலிவரி செய்யப்படுகிறது. "
                "உங்களுக்கு ஏதேனும் குறிப்பிட்ட பொருள் அல்லது ஆர்டர் உதவி தேவையா?"
            )
        return (
            "Village Fresh delivers pure farm-fresh cow milk, free-range poultry, and fresh daily catch directly from local village farms to your doorstep. "
            "How can I help you today? Ask about product prices, availability, or your order status!"
        )

    def _build_suggested_actions(self, intent: str, lang: str, data: Dict[str, Any]) -> List[str]:
        is_ta = (lang == "ta")
        if intent == "order_tracking":
            return ["ஆர்டர் வரலாறு", "உதவி மையம்", "புதிய பொருட்கள்"] if is_ta else ["Order History", "Need Help", "Browse Products"]
        if intent == "admin_metrics":
            return ["ஆர்டர்களை நிர்வகி", "இருப்பு சரிபார்", "அறிக்கைகள்"] if is_ta else ["Manage Orders", "Check Low Stock", "View Reports"]
        if intent == "product_inquiry":
            return ["பசும்பால் பார்க்க", "நாட்டுக்கோழி", "கார்ட் செல்ல"] if is_ta else ["Fresh Cow Milk", "Country Chicken", "Go to Cart"]
        return ["பசும்பால் விலை என்ன?", "எனது ஆர்டர் நிலை", "டெலிவரி நேரம்"] if is_ta else ["Fresh Milk Price", "Track My Order", "Delivery Timings"]
