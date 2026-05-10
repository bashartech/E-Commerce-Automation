from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from datetime import datetime
from app.database import get_db
from app.models.order import Order, OrderItem, OrderStatus, PaymentMethod, PaymentStatus
from app.models.cart import CartItem
from app.models.product import Product
from app.middleware.auth import get_current_user
from app.models.user import User
import random
import string

router = APIRouter(prefix="/api/orders", tags=["Orders"])

class ShippingAddress(BaseModel):
    full_name: str
    phone: str
    address_line1: str
    address_line2: str | None = None
    city: str
    state: str
    postal_code: str
    country: str

class CreateOrderRequest(BaseModel):
    payment_method: str
    shipping_address: ShippingAddress

class OrderItemResponse(BaseModel):
    product_id: str
    product_name: str
    quantity: int
    size: str
    price_at_purchase: float

class OrderResponse(BaseModel):
    id: str
    order_number: str
    total_amount: float
    status: str
    payment_method: str
    payment_status: str
    shipping_address: dict
    items: List[OrderItemResponse]
    created_at: str

def generate_order_number():
    year = datetime.now().year
    random_part = ''.join(random.choices(string.digits, k=6))
    return f"ORD-{year}-{random_part}"

@router.post("/create")
def create_order(
    request: CreateOrderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()

    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    total_amount = 0
    for item in cart_items:
        product = item.product
        if not product.is_available:
            raise HTTPException(status_code=400, detail=f"Product {product.name} is not available")
        if item.quantity > product.stock_quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {product.name}")
        price = float(product.discount_price or product.price)
        total_amount += price * item.quantity

    order = Order(
        user_id=current_user.id,
        order_number=generate_order_number(),
        total_amount=total_amount,
        payment_method=PaymentMethod(request.payment_method),
        shipping_address=request.shipping_address.dict()
    )
    db.add(order)
    db.flush()

    for item in cart_items:
        product = item.product
        price = float(product.discount_price or product.price)
        order_item = OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            size=item.selected_size,
            price_at_purchase=price
        )
        db.add(order_item)

        product.stock_quantity -= item.quantity

    for item in cart_items:
        db.delete(item)

    db.commit()
    db.refresh(order)

    # Send confirmation email
    email_sent = False
    try:
        from app.services.email_service import email_service

        email_items = []
        for item in order.items:
            product = item.product
            price = float(item.price_at_purchase)
            email_items.append({
                "name": product.name,
                "size": item.size,
                "quantity": item.quantity,
                "price": price,
                "subtotal": price * item.quantity
            })

        email_sent = email_service.send_order_confirmation(
            customer_email=current_user.email,
            customer_name=request.shipping_address.full_name,
            order_number=order.order_number,
            total_amount=float(order.total_amount),
            payment_method=request.payment_method.upper(),
            order_items=email_items,
            shipping_address=request.shipping_address.dict()
        )
    except Exception as e:
        print(f"Email error: {e}")

    return {
        "order_id": str(order.id),
        "order_number": order.order_number,
        "total_amount": float(order.total_amount),
        "payment_method": order.payment_method.value,
        "status": order.status.value,
        "email_sent": email_sent
    }

@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    items = []
    for item in order.items:
        items.append(OrderItemResponse(
            product_id=str(item.product_id),
            product_name=item.product.name,
            quantity=item.quantity,
            size=item.size,
            price_at_purchase=float(item.price_at_purchase)
        ))

    return OrderResponse(
        id=str(order.id),
        order_number=order.order_number,
        total_amount=float(order.total_amount),
        status=order.status.value,
        payment_method=order.payment_method.value,
        payment_status=order.payment_status.value,
        shipping_address=order.shipping_address,
        items=items,
        created_at=order.created_at.isoformat()
    )

@router.get("/", response_model=List[OrderResponse])
def get_user_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    orders = db.query(Order).filter(Order.user_id == current_user.id).order_by(Order.created_at.desc()).all()

    response = []
    for order in orders:
        items = []
        for item in order.items:
            items.append(OrderItemResponse(
                product_id=str(item.product_id),
                product_name=item.product.name,
                quantity=item.quantity,
                size=item.size,
                price_at_purchase=float(item.price_at_purchase)
            ))

        response.append(OrderResponse(
            id=str(order.id),
            order_number=order.order_number,
            total_amount=float(order.total_amount),
            status=order.status.value,
            payment_method=order.payment_method.value,
            payment_status=order.payment_status.value,
            shipping_address=order.shipping_address,
            items=items,
            created_at=order.created_at.isoformat()
        ))

    return response

@router.patch("/{order_id}/status")
def update_order_status(
    order_id: str,
    status: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    try:
        order.status = OrderStatus(status)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid status")

    db.commit()
    return {"message": "Order status updated", "status": order.status.value}
