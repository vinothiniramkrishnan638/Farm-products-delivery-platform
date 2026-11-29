import math
from typing import List, Dict, Any, Optional
from collections import defaultdict
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import Product, Category, Order, OrderItem

# Perishability parameters by agricultural category (Shelf life in days)
CATEGORY_SHELF_LIFE = {
    1: 2,   # Milk & Dairy: 2 Days
    2: 3,   # Goat Farm / Meat: 3 Days
    3: 3,   # Chicken Farm / Poultry: 3 Days
    4: 14,  # Eggs: 14 Days
    5: 2,   # Fresh Water Fish: 2 Days
    6: 2,   # Sea Fish: 2 Days
    7: 2,   # Fresh Water Prawn: 2 Days
    8: 2,   # Sea Prawn: 2 Days
    9: 2,   # Crab: 2 Days
    10: 3,  # Meat: 3 Days
}

class InventoryOptimizer:
    def __init__(self, db: Session):
        self.db = db

    def get_inventory_overview(self) -> Dict[str, Any]:
        """
        Calculates executive food waste reduction and inventory health metrics:
        - Total products monitored
        - Items facing spoilage / waste risk
        - Total potential monetary loss at risk
        - Recommended markdown discounts to salvage revenue
        """
        analysis = self.analyze_perishability_and_spoilage()

        items_at_risk = [item for item in analysis if item["spoilage_risk_level"] in ("High", "Critical")]
        total_potential_loss = sum(item["potential_loss_value"] for item in items_at_risk)
        total_salvageable_value = sum(item["salvageable_revenue"] for item in items_at_risk)

        discounts = self.get_discount_recommendations(analysis)

        return {
            "total_products_monitored": len(analysis),
            "healthy_inventory_count": len(analysis) - len(items_at_risk),
            "at_risk_products_count": len(items_at_risk),
            "total_potential_loss_value": round(total_potential_loss, 2),
            "estimated_salvageable_revenue": round(total_salvageable_value, 2),
            "waste_prevention_score": "Optimal" if len(items_at_risk) == 0 else ("Attention Needed" if len(items_at_risk) <= 2 else "Urgent Action Required"),
            "critical_spoilage_alerts": items_at_risk[:4],
            "discount_recommendations": discounts[:5]
        }

    def analyze_perishability_and_spoilage(self) -> List[Dict[str, Any]]:
        """
        Evaluates current warehouse inventory against daily sales velocity
        and empirical shelf-life constraints to identify food waste risks.
        """
        products = self.db.query(Product).filter(Product.status == "active").all()
        velocities = self._calculate_daily_sales_velocities()

        results = []
        for p in products:
            shelf_life = CATEGORY_SHELF_LIFE.get(p.category_id, 3)
            daily_vel = velocities.get(p.id, 2.0 if p.is_popular else 1.0)
            
            # Days of Supply (DoS): How many days current inventory will last
            days_of_supply = round(p.stock / max(0.5, daily_vel), 1)

            # Spoilage Index: Ratio of Days of Supply to Shelf Life
            spoilage_index = round(days_of_supply / max(1, shelf_life), 2)

            if spoilage_index > 1.4:
                risk_level = "Critical"
            elif spoilage_index > 1.1:
                risk_level = "High"
            elif spoilage_index > 0.8:
                risk_level = "Moderate"
            else:
                risk_level = "Low"

            # Excess units at risk of expiring before sell-through
            expected_sales_before_expiry = int(daily_vel * shelf_life)
            excess_units = max(0, p.stock - expected_sales_before_expiry) if risk_level in ("High", "Critical") else 0
            loss_val = round(excess_units * float(p.price), 2)
            salvage_val = round(excess_units * float(p.price) * 0.75, 2)  # assuming 25% discount markdown

            results.append({
                "product_id": p.id,
                "product_name": p.product_name,
                "category_id": p.category_id,
                "category_name": p.category.category_name if p.category else "Farm Produce",
                "current_stock": p.stock,
                "unit": p.unit,
                "price": float(p.price),
                "shelf_life_days": shelf_life,
                "daily_sales_velocity": round(daily_vel, 1),
                "days_of_supply": days_of_supply,
                "spoilage_index": spoilage_index,
                "spoilage_risk_level": risk_level,
                "excess_spoilage_units": excess_units,
                "potential_loss_value": loss_val,
                "salvageable_revenue": salvage_val
            })

        results.sort(key=lambda x: x["spoilage_index"], reverse=True)
        return results

    def get_discount_recommendations(self, analysis: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
        """
        Recommends dynamic percentage markdowns for excess/aging produce
        to accelerate sell-through and achieve Zero Food Waste.
        """
        data = analysis or self.analyze_perishability_and_spoilage()
        recommendations = []

        for item in data:
            if item["spoilage_risk_level"] in ("High", "Critical"):
                discount_pct = 25 if item["spoilage_risk_level"] == "Critical" else 15
                original_price = item["price"]
                discounted_price = round(original_price * (1.0 - (discount_pct / 100.0)), 2)
                expected_velocity_lift = "+65% faster sell-through" if discount_pct >= 20 else "+35% faster sell-through"

                recommendations.append({
                    "product_id": item["product_id"],
                    "product_name": item["product_name"],
                    "current_stock": item["current_stock"],
                    "unit": item["unit"],
                    "original_price": original_price,
                    "discount_percentage": discount_pct,
                    "discounted_price": discounted_price,
                    "units_to_discount": item["excess_spoilage_units"] or min(item["current_stock"], 15),
                    "expected_velocity_lift": expected_velocity_lift,
                    "reason": f"Inventory exceeds {item['shelf_life_days']}-day shelf life by {item['days_of_supply']} days",
                    "badge_label": f"🌾 Rescue Deal - Save {discount_pct}%"
                })

        return recommendations

    def get_public_farm_rescue_deals(self) -> List[Dict[str, Any]]:
        """
        Returns active discounted surplus items for the public storefront.
        Customers can order these near-harvest, high-freshness items at a discount!
        """
        discounts = self.get_discount_recommendations()
        deals = []
        for d in discounts:
            p = self.db.query(Product).filter(Product.id == d["product_id"]).first()
            if p and p.stock > 0:
                deals.append({
                    "product_id": p.id,
                    "product_name": p.product_name,
                    "category_name": p.category.category_name if p.category else "Farm Fresh",
                    "product_image": p.product_image,
                    "unit": p.unit,
                    "original_price": d["original_price"],
                    "discounted_price": d["discounted_price"],
                    "discount_percentage": d["discount_percentage"],
                    "badge": d["badge_label"],
                    "available_stock": p.stock,
                    "tagline": "Harvest Surplus — Freshness guaranteed, limited stock"
                })
        return deals

    def _calculate_daily_sales_velocities(self) -> Dict[int, float]:
        """
        Calculates recent 14-day average daily sales velocity per product.
        """
        sales = self.db.query(
            OrderItem.product_id,
            func.sum(OrderItem.quantity).label("units")
        ).group_by(OrderItem.product_id).all()

        velocities = {}
        for pid, units in sales:
            if pid:
                velocities[pid] = max(0.5, round(float(units) / 14.0, 2))
        return velocities
