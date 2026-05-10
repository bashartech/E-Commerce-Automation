# Import the actual functions, not the decorated versions
from agents import function_tool, RunContextWrapper
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Any, List, Dict
from app.models.product import Product
from app.models.cart import CartItem
from app.models.order import Order, OrderItem, OrderStatus, PaymentMethod, PaymentStatus
from app.models.user import User
import uuid
import random
import string
from datetime import datetime


# Direct function implementations without @function_tool decorator
def search_products(context: Dict, query: str = "", category: str = "", min_price: float = 0, max_price: float = 10000, size: str = "") -> List[Dict]:
    """Search for products based on filters."""
    db: Session = context["context"].get("db")

    # Build query
    db_query = db.query(Product).filter(Product.is_available == True)

    if category:
        db_query = db_query.filter(Product.category == category)

    if min_price > 0:
        db_query = db_query.filter(Product.price >= min_price)

    if max_price < 10000:
        db_query = db_query.filter(Product.price <= max_price)

    if size:
        db_query = db_query.filter(Product.sizes.contains([size]))

    if query:
        db_query = db_query.filter(
            or_(
                Product.name.ilike(f"%{query}%"),
                Product.description.ilike(f"%{query}%")
            )
        )

    products = db_query.limit(10).all()

    return [{
        "id": str(p.id),
        "name": p.name,
        "description": p.description[:200] + "..." if len(p.description) > 200 else p.description,
        "category": p.category,
        "price": float(p.price),
        "discount_price": float(p.discount_price) if p.discount_price else None,
        "sizes": p.sizes,
        "stock": p.stock_quantity,
        "image": p.images[0] if p.images else None
    } for p in products]


def get_cart(context: Dict) -> Dict:
    """Get the user's current shopping cart contents."""
    db: Session = context["context"].get("db")
    user_id = context["context"].get("user_id")

    cart_items = db.query(CartItem).filter(CartItem.user_id == user_id).all()

    if not cart_items:
        return {
            "items": [],
            "total": 0,
            "item_count": 0,
            "message": "Your cart is empty"
        }

    items = []
    total = 0

    for item in cart_items:
        product = item.product
        price = float(product.discount_price or product.price)
        subtotal = price * item.quantity
        total += subtotal

        items.append({
            "cart_item_id": str(item.id),
            "product_id": str(product.id),
            "name": product.name,
            "size": item.selected_size,
            "quantity": item.quantity,
            "price": price,
            "subtotal": subtotal,
            "image": product.images[0] if product.images else None
        })

    return {
        "items": items,
        "total": total,
        "item_count": len(items)
    }


def add_to_cart(context: Dict, product_id: str, quantity: int, size: str) -> Dict:
    """Add a product to the user's shopping cart."""
    db: Session = context["context"].get("db")
    user_id = context["context"].get("user_id")

    try:
        # Validate product
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return {"success": False, "message": "Product not found"}

        # Validate size
        if size not in product.sizes:
            return {
                "success": False,
                "message": f"Size {size} not available. Available sizes: {', '.join(product.sizes)}"
            }

        # Check stock
        if product.stock_quantity < quantity:
            return {
                "success": False,
                "message": f"Only {product.stock_quantity} items in stock"
            }

        # Check if item already in cart
        existing_item = db.query(CartItem).filter(
            CartItem.user_id == user_id,
            CartItem.product_id == product_id,
            CartItem.selected_size == size
        ).first()

        if existing_item:
            existing_item.quantity += quantity
        else:
            new_item = CartItem(
                user_id=user_id,
                product_id=product_id,
                quantity=quantity,
                selected_size=size
            )
            db.add(new_item)

        db.commit()

        return {
            "success": True,
            "message": f"Added {quantity} x {product.name} (Size: {size}) to your cart. Check your cart page in the UI!"
        }
    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "message": f"Error adding to cart: {str(e)}"
        }


def get_product_details(context: Dict, product_id: str) -> Dict:
    """Get detailed information about a specific product."""
    db: Session = context["context"].get("db")
    product = db.query(Product).filter(Product.id == product_id).first()

    if not product:
        return {"error": "Product not found"}

    return {
        "id": str(product.id),
        "name": product.name,
        "description": product.description,
        "category": product.category,
        "price": float(product.price),
        "discount_price": float(product.discount_price) if product.discount_price else None,
        "sizes": product.sizes,
        "stock": product.stock_quantity,
        "images": product.images,
        "is_available": product.is_available
    }


def remove_from_cart(context: Dict, cart_item_id: str) -> Dict:
    """Remove an item from the user's shopping cart."""
    db: Session = context["context"].get("db")
    user_id = context["context"].get("user_id")

    try:
        cart_item = db.query(CartItem).filter(
            CartItem.id == cart_item_id,
            CartItem.user_id == user_id
        ).first()

        if not cart_item:
            return {"success": False, "message": "Item not found in your cart"}

        product_name = cart_item.product.name
        db.delete(cart_item)
        db.commit()

        return {
            "success": True,
            "message": f"Removed {product_name} from your cart"
        }
    except Exception as e:
        db.rollback()
        return {"success": False, "message": f"Error removing item: {str(e)}"}


def update_cart_quantity(context: Dict, cart_item_id: str, quantity: int) -> Dict:
    """Update the quantity of an item in the cart."""
    db: Session = context["context"].get("db")
    user_id = context["context"].get("user_id")

    try:
        cart_item = db.query(CartItem).filter(
            CartItem.id == cart_item_id,
            CartItem.user_id == user_id
        ).first()

        if not cart_item:
            return {"success": False, "message": "Item not found in your cart"}

        if quantity <= 0:
            return {"success": False, "message": "Quantity must be greater than 0"}

        if cart_item.product.stock_quantity < quantity:
            return {
                "success": False,
                "message": f"Only {cart_item.product.stock_quantity} items in stock"
            }

        cart_item.quantity = quantity
        db.commit()

        return {
            "success": True,
            "message": f"Updated {cart_item.product.name} quantity to {quantity}"
        }
    except Exception as e:
        db.rollback()
        return {"success": False, "message": f"Error updating quantity: {str(e)}"}


def generate_order_number() -> str:
    """Generate unique order number."""
    year = datetime.now().year
    random_part = ''.join(random.choices(string.digits, k=6))
    return f"ORD-{year}-{random_part}"


def create_order_with_notification(
    context: Dict,
    full_name: str,
    phone: str,
    address_line1: str,
    city: str,
    state: str,
    postal_code: str,
    country: str,
    payment_method: str,
    address_line2: str = ""
) -> Dict:
    """
    Create order from cart and send confirmation email automatically.

    Args:
        full_name: Customer's full name
        phone: Contact phone number
        address_line1: Street address line 1
        city: City name
        state: State or province
        postal_code: ZIP or postal code
        country: Country name
        payment_method: Payment method (stripe or cod)
        address_line2: Street address line 2 (optional)

    Returns:
        Order details with confirmation
    """
    db: Session = context["context"].get("db")
    user_id = context["context"].get("user_id")

    try:
        # Get user details
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"success": False, "message": "User not found"}

        # Get cart items
        cart_items = db.query(CartItem).filter(CartItem.user_id == user_id).all()

        if not cart_items:
            return {"success": False, "message": "Your cart is empty. Add items before checkout."}

        # Validate payment method
        if payment_method.lower() not in ['stripe', 'cod']:
            return {"success": False, "message": "Invalid payment method. Choose 'stripe' or 'cod'"}

        # Calculate total and validate stock
        total_amount = 0
        order_items_data = []

        for item in cart_items:
            product = item.product

            if not product.is_available:
                return {
                    "success": False,
                    "message": f"Product '{product.name}' is no longer available"
                }

            if item.quantity > product.stock_quantity:
                return {
                    "success": False,
                    "message": f"Insufficient stock for '{product.name}'. Only {product.stock_quantity} available."
                }

            price = float(product.discount_price or product.price)
            subtotal = price * item.quantity
            total_amount += subtotal

            order_items_data.append({
                "product": product,
                "quantity": item.quantity,
                "size": item.selected_size,
                "price": price,
                "name": product.name,
                "subtotal": subtotal
            })

        # Create shipping address
        shipping_address = {
            "full_name": full_name,
            "phone": phone,
            "address_line1": address_line1,
            "address_line2": address_line2,
            "city": city,
            "state": state,
            "postal_code": postal_code,
            "country": country
        }

        # Generate order number
        order_number = generate_order_number()

        # Create order
        order = Order(
            user_id=user_id,
            order_number=order_number,
            total_amount=total_amount,
            payment_method=PaymentMethod(payment_method.lower()),
            payment_status=PaymentStatus.PENDING,
            status=OrderStatus.PENDING,
            shipping_address=shipping_address
        )
        db.add(order)
        db.flush()

        # Create order items and reduce stock
        for item_data in order_items_data:
            order_item = OrderItem(
                order_id=order.id,
                product_id=item_data["product"].id,
                quantity=item_data["quantity"],
                size=item_data["size"],
                price_at_purchase=item_data["price"]
            )
            db.add(order_item)

            # Reduce stock
            item_data["product"].stock_quantity -= item_data["quantity"]

        # Clear cart
        for item in cart_items:
            db.delete(item)

        db.commit()

        # Send confirmation email
        try:
            from app.services.email_service import email_service

            email_items = [
                {
                    "name": item["name"],
                    "size": item["size"],
                    "quantity": item["quantity"],
                    "price": item["price"],
                    "subtotal": item["subtotal"]
                }
                for item in order_items_data
            ]

            email_sent = email_service.send_order_confirmation(
                customer_email=user.email,
                customer_name=full_name,
                order_number=order_number,
                total_amount=total_amount,
                payment_method=payment_method.upper(),
                order_items=email_items,
                shipping_address=shipping_address
            )

            email_status = "✅ Confirmation email sent" if email_sent else "⚠️ Email failed (order still created)"
        except Exception as e:
            email_status = f"⚠️ Email error: {str(e)}"
            print(f"Email error: {e}")

        return {
            "success": True,
            "order_number": order_number,
            "total_amount": total_amount,
            "payment_method": payment_method.upper(),
            "payment_status": "PENDING",
            "email_status": email_status,
            "message": f"Order created successfully!\n\nOrder Number: {order_number}\nTotal: ${total_amount:.2f}\nPayment: {payment_method.upper()}\n\n{email_status}\n\n{'Please complete payment via Stripe link in your email' if payment_method.lower() == 'stripe' else 'Payment will be collected on delivery'}\n\nYou'll receive an invoice once payment is verified."
        }

    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "message": f"Failed to create order: {str(e)}"
        }


def get_order_status(context: Dict, order_number: str) -> Dict:
    """
    Get order status and details by order number.

    Args:
        order_number: The order number to track

    Returns:
        Order status and details
    """
    db: Session = context["context"].get("db")
    user_id = context["context"].get("user_id")

    try:
        order = db.query(Order).filter(
            Order.order_number == order_number,
            Order.user_id == user_id
        ).first()

        if not order:
            return {
                "success": False,
                "message": f"Order {order_number} not found or doesn't belong to you"
            }

        # Get order items
        items = []
        for item in order.items:
            items.append({
                "name": item.product.name,
                "size": item.size,
                "quantity": item.quantity,
                "price": float(item.price_at_purchase)
            })

        status_emoji = {
            "pending": "⏳",
            "confirmed": "✅",
            "shipped": "🚚",
            "delivered": "📦",
            "cancelled": "❌"
        }

        payment_emoji = {
            "pending": "⏳",
            "completed": "✅",
            "failed": "❌"
        }

        return {
            "success": True,
            "order_number": order_number,
            "status": order.status.value,
            "payment_status": order.payment_status.value,
            "total_amount": float(order.total_amount),
            "payment_method": order.payment_method.value.upper(),
            "created_at": order.created_at.strftime("%B %d, %Y at %I:%M %p"),
            "items": items,
            "shipping_address": order.shipping_address,
            "message": f"{status_emoji.get(order.status.value, '📦')} Order Status: {order.status.value.upper()}\n{payment_emoji.get(order.payment_status.value, '💳')} Payment: {order.payment_status.value.upper()}\n💰 Total: ${float(order.total_amount):.2f}\n📅 Ordered: {order.created_at.strftime('%B %d, %Y')}"
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"Error fetching order: {str(e)}"
        }
