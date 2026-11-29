import math
from typing import List, Dict, Any, Optional
from collections import Counter
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import Product, Order, OrderItem, Category

class RecommendationEngine:
    def __init__(self, db: Session):
        self.db = db

    def get_personalized_recommendations(
        self,
        customer_id: Optional[str] = None,
        limit: int = 6
    ) -> List[Dict[str, Any]]:
        """
        Generates personalized product recommendations.
        - For authenticated customers: Uses their order history, category affinity, and purchasing habits.
        - For guests: Uses a hybrid blend of popularity, featured status, and high-stock availability.
        """
        active_products = self.db.query(Product).filter(
            Product.status == "active",
            Product.stock > 0
        ).all()

        if not active_products:
            return []

        # Step 1: Customer Order History Profile
        purchased_product_ids = set()
        category_affinity = Counter()

        if customer_id:
            customer_orders = self.db.query(Order).filter(
                Order.customer_id == customer_id,
                Order.order_status.in_(["Delivered", "Confirmed", "Preparing", "Out for Delivery"])
            ).all()

            for order in customer_orders:
                for item in order.items:
                    purchased_product_ids.add(item.product_id)
                    if item.product and item.product.category_id:
                        category_affinity[item.product.category_id] += item.quantity

        total_customer_purchases = sum(category_affinity.values())

        # Step 2: Score Candidate Products
        scored_products = []
        for p in active_products:
            score = 0.0
            reasons = []

            # Affinity bonus (up to +0.50)
            if total_customer_purchases > 0 and p.category_id in category_affinity:
                affinity_ratio = category_affinity[p.category_id] / total_customer_purchases
                score += affinity_ratio * 0.50
                reasons.append("Matches your preferred farm category")

            # Popularity & Featured flags
            if p.is_popular:
                score += 0.25
                reasons.append("Popular customer choice")
            if p.is_featured:
                score += 0.15
                reasons.append("Featured farm special")

            # High stock availability bonus
            if p.stock >= 20:
                score += 0.10
                reasons.append("Freshly harvested & in stock")

            # Repurchase vs Discovery balance: slight boost for items in favorite category not yet bought
            if p.id not in purchased_product_ids and category_affinity.get(p.category_id, 0) > 0:
                score += 0.10
                reasons.append("New item you might love")

            match_pct = min(98, max(65, int(score * 100) if score > 0 else 72))

            scored_products.append({
                "product": p,
                "score": score,
                "match_percentage": match_pct,
                "reason": reasons[0] if reasons else "Farm Fresh Selection"
            })

        # Step 3: Sort by calculated score descending
        scored_products.sort(key=lambda x: x["score"], reverse=True)

        results = []
        for item in scored_products[:limit]:
            p = item["product"]
            results.append({
                "id": p.id,
                "product_name": p.product_name,
                "category_id": p.category_id,
                "category_name": p.category.category_name if p.category else "Farm Produce",
                "description": p.description,
                "price": float(p.price),
                "stock": p.stock,
                "unit": p.unit,
                "product_image": p.product_image,
                "match_percentage": item["match_percentage"],
                "recommendation_reason": item["reason"]
            })

        return results

    def get_frequently_bought_together(
        self,
        product_id: int,
        limit: int = 4
    ) -> List[Dict[str, Any]]:
        """
        Mines transaction baskets to find products frequently co-occurring in the same order.
        If order history is small, blends with semantic content synergy.
        """
        # Step 1: Find all orders containing target product
        target_orders_stmt = (
            self.db.query(OrderItem.order_id)
            .filter(OrderItem.product_id == product_id)
            .scalar_subquery()
        )

        # Step 2: Count co-occurring items in those orders
        co_occurrences = self.db.query(
            OrderItem.product_id,
            func.count(OrderItem.id).label("count")
        ).filter(
            OrderItem.order_id == target_orders_stmt,
            OrderItem.product_id != product_id
        ).group_by(OrderItem.product_id).order_by(func.count(OrderItem.id).desc()).limit(limit).all()

        co_bought_ids = {row[0]: row[1] for row in co_occurrences}

        # Step 3: If co-occurrences exist, return them with confidence
        results = []
        if co_bought_ids:
            max_count = max(co_bought_ids.values())
            for pid, count in co_bought_ids.items():
                p = self.db.query(Product).filter(Product.id == pid, Product.status == "active").first()
                if p and p.stock > 0:
                    confidence = min(96, int(60 + (count / max(1, max_count)) * 35))
                    results.append(self._format_product_dict(p, confidence, "Frequently bought together by customers"))

        # Step 4: If insufficient transaction pairs exist (cold-start), use Content Synergy
        if len(results) < limit:
            content_candidates = self.get_content_based_recommendations(product_id, limit=limit - len(results))
            existing_ids = {r["id"] for r in results}
            for candidate in content_candidates:
                if candidate["id"] not in existing_ids:
                    results.append(candidate)

        return results[:limit]

    def get_content_based_recommendations(
        self,
        product_id: int,
        limit: int = 4
    ) -> List[Dict[str, Any]]:
        """
        Computes multi-attribute cosine similarity across category, unit, price tier, and keywords.
        """
        target = self.db.query(Product).filter(Product.id == product_id).first()
        if not target:
            return []

        candidates = self.db.query(Product).filter(
            Product.id != product_id,
            Product.status == "active",
            Product.stock > 0
        ).all()

        scored = []
        for p in candidates:
            sim = self._calculate_cosine_similarity(target, p)
            scored.append((sim, p))

        scored.sort(key=lambda x: x[0], reverse=True)

        results = []
        for sim, p in scored[:limit]:
            match_pct = int(sim * 100)
            reason = f"Complementary to {target.product_name}" if p.category_id != target.category_id else f"Similar {p.category.category_name if p.category else 'product'}"
            results.append(self._format_product_dict(p, match_pct, reason))

        return results

    def _calculate_cosine_similarity(self, a: Product, b: Product) -> float:
        """
        Multi-attribute feature matching vector:
        - Category match: 0.40
        - Unit synergy: 0.15
        - Price proximity: 0.25
        - Name/token overlap: 0.20
        """
        cat_sim = 1.0 if a.category_id == b.category_id else 0.0
        unit_sim = 1.0 if a.unit == b.unit else 0.0

        p1, p2 = float(a.price), float(b.price)
        max_p = max(p1, p2, 1.0)
        price_sim = 1.0 - (abs(p1 - p2) / max_p)

        tokens_a = set(a.product_name.lower().split())
        tokens_b = set(b.product_name.lower().split())
        token_sim = len(tokens_a & tokens_b) / max(1, len(tokens_a | tokens_b))

        composite = (cat_sim * 0.40) + (unit_sim * 0.15) + (price_sim * 0.25) + (token_sim * 0.20)
        return min(0.98, max(0.40, composite))

    def _format_product_dict(self, p: Product, confidence: int, reason: str) -> Dict[str, Any]:
        return {
            "id": p.id,
            "product_name": p.product_name,
            "category_id": p.category_id,
            "category_name": p.category.category_name if p.category else "Farm Produce",
            "description": p.description,
            "price": float(p.price),
            "stock": p.stock,
            "unit": p.unit,
            "product_image": p.product_image,
            "match_percentage": confidence,
            "recommendation_reason": reason
        }
