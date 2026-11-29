import random
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import Order, OrderItem, OrderStatusHistory, Customer, CustomerAddress, Product

def seed_synthetic_order_history(db: Session, target_order_count: int = 35) -> int:
    """
    Seeds realistic historical order transactions over the past 30 days
    if order history is sparse, allowing Machine Learning forecasting models
    to train and demonstrate realistic seasonal patterns.
    """
    existing_count = db.query(func.count(Order.order_id)).scalar() or 0
    if existing_count >= target_order_count:
        return 0

    # Ensure a customer and address exist
    customer = db.query(Customer).first()
    if not customer:
        return 0

    address = db.query(CustomerAddress).filter(CustomerAddress.customer_id == customer.customer_id).first()
    if not address:
        address = CustomerAddress(
            customer_id=customer.customer_id,
            full_name=customer.full_name,
            mobile_number=customer.mobile_number,
            address="14 Farmer Market Road",
            village="Madurai Rural",
            district="Madurai",
            state="Tamil Nadu",
            pincode="625001",
            is_default=True
        )
        db.add(address)
        db.commit()
        db.refresh(address)

    products = db.query(Product).filter(Product.status == "active").all()
    if not products:
        return 0

    orders_to_create = target_order_count - existing_count
    created = 0
    now = datetime.now(timezone.utc)

    for i in range(orders_to_create):
        # Distribute orders across past 28 days
        days_ago = random.randint(1, 28)
        created_time = now - timedelta(days=days_ago, hours=random.randint(6, 18), minutes=random.randint(0, 59))
        
        # Pick 1 to 3 items per basket
        basket_products = random.sample(products, k=random.randint(1, min(3, len(products))))
        total_amount = 0.0

        order_id = f"HIST{existing_count + i + 1:04d}"
        
        order = Order(
            order_id=order_id,
            customer_id=customer.customer_id,
            address_id=address.id,
            total_amount=0.0,
            payment_method=random.choice(["COD", "ONLINE"]),
            order_status="Delivered",
            delivery_partner_name="Murugan Delivery",
            created_at=created_time
        )
        db.add(order)

        for prod in basket_products:
            qty = random.randint(1, 3)
            price = float(prod.price)
            item_total = price * qty
            total_amount += item_total

            order_item = OrderItem(
                order_id=order_id,
                product_id=prod.id,
                quantity=qty,
                price=price
            )
            db.add(order_item)

        order.total_amount = round(total_amount, 2)

        history_entry = OrderStatusHistory(
            order_id=order_id,
            status="Delivered",
            updated_by="System Seeder",
            updated_at=created_time
        )
        db.add(history_entry)
        created += 1

    db.commit()
    return created
