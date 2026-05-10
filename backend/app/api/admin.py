from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models.order import Order, OrderItem, OrderStatus, PaymentStatus
from app.models.user import User
from app.middleware.auth import get_current_user
from app.services.invoice_service import invoice_service
from app.services.email_service import email_service
import os

router = APIRouter(prefix="/api/admin", tags=["Admin"])


# Pydantic models
class OrderItemResponse(BaseModel):
    product_id: str
    product_name: str
    quantity: int
    size: str
    price_at_purchase: float


class OrderListResponse(BaseModel):
    id: str
    order_number: str
    customer_name: str
    customer_email: str
    total_amount: float
    status: str
    payment_status: str
    payment_method: str
    created_at: str


class OrderDetailResponse(BaseModel):
    id: str
    order_number: str
    customer_name: str
    customer_email: str
    customer_phone: str
    total_amount: float
    status: str
    payment_status: str
    payment_method: str
    shipping_address: dict
    items: List[OrderItemResponse]
    created_at: str
    updated_at: str


class UpdateOrderStatusRequest(BaseModel):
    status: str


class ConfirmPaymentRequest(BaseModel):
    send_invoice: bool = True


# Middleware to check admin role
def verify_admin(current_user: User = Depends(get_current_user)):
    """Verify user has admin privileges."""
    # TODO: Add proper admin role check
    # For now, you can add an 'is_admin' field to User model
    # if not current_user.is_admin:
    #     raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


@router.get("/orders", response_model=List[OrderListResponse])
def list_orders(
    status: Optional[str] = Query(None, description="Filter by order status"),
    payment_status: Optional[str] = Query(None, description="Filter by payment status"),
    search: Optional[str] = Query(None, description="Search by order number or customer name"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """
    Get list of all orders with filters (Admin only).

    Filters:
    - status: pending, confirmed, shipped, delivered, cancelled
    - payment_status: pending, completed, failed
    - search: Search by order number or customer name
    """
    query = db.query(Order)

    # Apply filters
    if status:
        try:
            query = query.filter(Order.status == OrderStatus(status.lower()))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status")

    if payment_status:
        try:
            query = query.filter(Order.payment_status == PaymentStatus(payment_status.lower()))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid payment status")

    if search:
        query = query.join(User).filter(
            or_(
                Order.order_number.ilike(f"%{search}%"),
                User.full_name.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%")
            )
        )

    # Get total count
    total = query.count()

    # Apply pagination and ordering
    orders = query.order_by(desc(Order.created_at)).offset(offset).limit(limit).all()

    response = []
    for order in orders:
        user = db.query(User).filter(User.id == order.user_id).first()
        response.append(OrderListResponse(
            id=str(order.id),
            order_number=order.order_number,
            customer_name=order.shipping_address.get('full_name', 'N/A'),
            customer_email=user.email if user else 'N/A',
            total_amount=float(order.total_amount),
            status=order.status.value,
            payment_status=order.payment_status.value,
            payment_method=order.payment_method.value,
            created_at=order.created_at.isoformat()
        ))

    return response


@router.get("/orders/{order_id}", response_model=OrderDetailResponse)
def get_order_details(
    order_id: str,
    current_user: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Get detailed information about a specific order (Admin only)."""
    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    user = db.query(User).filter(User.id == order.user_id).first()

    items = []
    for item in order.items:
        items.append(OrderItemResponse(
            product_id=str(item.product_id),
            product_name=item.product.name,
            quantity=item.quantity,
            size=item.size,
            price_at_purchase=float(item.price_at_purchase)
        ))

    return OrderDetailResponse(
        id=str(order.id),
        order_number=order.order_number,
        customer_name=order.shipping_address.get('full_name', 'N/A'),
        customer_email=user.email if user else 'N/A',
        customer_phone=order.shipping_address.get('phone', 'N/A'),
        total_amount=float(order.total_amount),
        status=order.status.value,
        payment_status=order.payment_status.value,
        payment_method=order.payment_method.value,
        shipping_address=order.shipping_address,
        items=items,
        created_at=order.created_at.isoformat(),
        updated_at=order.updated_at.isoformat()
    )


@router.patch("/orders/{order_id}/status")
def update_order_status(
    order_id: str,
    request: UpdateOrderStatusRequest,
    current_user: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Update order status (Admin only)."""
    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    try:
        new_status = OrderStatus(request.status.lower())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Valid options: {', '.join([s.value for s in OrderStatus])}"
        )

    old_status = order.status
    order.status = new_status
    order.updated_at = datetime.utcnow()
    db.commit()

    return {
        "success": True,
        "message": f"Order status updated from {old_status.value} to {new_status.value}",
        "order_number": order.order_number,
        "new_status": new_status.value
    }


@router.post("/orders/{order_id}/confirm-payment")
def confirm_payment(
    order_id: str,
    request: ConfirmPaymentRequest,
    current_user: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """
    Confirm payment for an order (Admin only).
    Typically used for COD orders after delivery.
    Automatically generates and sends invoice if requested.
    """
    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order.payment_status == PaymentStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Payment already confirmed")

    # Update payment status
    order.payment_status = PaymentStatus.COMPLETED
    order.status = OrderStatus.CONFIRMED
    order.updated_at = datetime.utcnow()
    db.commit()

    response = {
        "success": True,
        "message": "Payment confirmed successfully",
        "order_number": order.order_number
    }

    # Generate and send invoice if requested
    if request.send_invoice:
        try:
            user = db.query(User).filter(User.id == order.user_id).first()

            # Prepare order items for invoice
            order_items = []
            for item in order.items:
                order_items.append({
                    "name": item.product.name,
                    "size": item.size,
                    "quantity": item.quantity,
                    "price": float(item.price_at_purchase),
                    "subtotal": float(item.price_at_purchase) * item.quantity
                })

            # Generate invoice
            invoice_path = invoice_service.generate_invoice(
                order_number=order.order_number,
                customer_name=order.shipping_address.get('full_name', 'N/A'),
                customer_email=user.email if user else 'N/A',
                shipping_address=order.shipping_address,
                order_items=order_items,
                total_amount=float(order.total_amount),
                payment_method=order.payment_method.value,
                order_date=order.created_at
            )

            # Send invoice email
            if user:
                email_sent = email_service.send_invoice_email(
                    customer_email=user.email,
                    customer_name=order.shipping_address.get('full_name', 'N/A'),
                    order_number=order.order_number,
                    invoice_path=invoice_path
                )

                response["invoice_generated"] = True
                response["invoice_sent"] = email_sent
                response["invoice_path"] = invoice_path
            else:
                response["invoice_generated"] = True
                response["invoice_sent"] = False
                response["message"] += " (Invoice generated but email not sent - user not found)"

        except Exception as e:
            response["invoice_error"] = str(e)
            response["message"] += f" (Invoice generation failed: {str(e)})"

    return response


@router.get("/orders/{order_id}/invoice")
def generate_invoice(
    order_id: str,
    current_user: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Generate invoice for an order (Admin only)."""
    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    user = db.query(User).filter(User.id == order.user_id).first()

    # Prepare order items
    order_items = []
    for item in order.items:
        order_items.append({
            "name": item.product.name,
            "size": item.size,
            "quantity": item.quantity,
            "price": float(item.price_at_purchase),
            "subtotal": float(item.price_at_purchase) * item.quantity
        })

    try:
        # Generate invoice
        invoice_path = invoice_service.generate_invoice(
            order_number=order.order_number,
            customer_name=order.shipping_address.get('full_name', 'N/A'),
            customer_email=user.email if user else 'N/A',
            shipping_address=order.shipping_address,
            order_items=order_items,
            total_amount=float(order.total_amount),
            payment_method=order.payment_method.value,
            order_date=order.created_at
        )

        return {
            "success": True,
            "invoice_path": invoice_path,
            "order_number": order.order_number,
            "message": "Invoice generated successfully"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate invoice: {str(e)}")


@router.get("/stats")
def get_dashboard_stats(
    current_user: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Get dashboard statistics (Admin only)."""

    # Total orders
    total_orders = db.query(Order).count()

    # Pending orders
    pending_orders = db.query(Order).filter(Order.status == OrderStatus.PENDING).count()

    # Pending payments
    pending_payments = db.query(Order).filter(Order.payment_status == PaymentStatus.PENDING).count()

    # Total revenue (completed payments only)
    completed_orders = db.query(Order).filter(Order.payment_status == PaymentStatus.COMPLETED).all()
    total_revenue = sum(float(order.total_amount) for order in completed_orders)

    # Orders by status
    orders_by_status = {}
    for status in OrderStatus:
        count = db.query(Order).filter(Order.status == status).count()
        orders_by_status[status.value] = count

    return {
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "pending_payments": pending_payments,
        "total_revenue": total_revenue,
        "orders_by_status": orders_by_status
    }
