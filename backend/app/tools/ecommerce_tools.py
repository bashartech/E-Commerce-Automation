from agents import function_tool, RunContextWrapper
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Any, List, Dict
from app.models.product import Product
from app.models.cart import CartItem
from app.models.order import Order, OrderItem, OrderStatus, PaymentMethod
from pydantic import BaseModel
import random
import string
from datetime import datetime


# ============================================================
# Tool Input/Output Types
# ============================================================

class ProductSearchResult(BaseModel):
    """Product search result."""
    id: str
    name: str
    description: str
    category: str
    price: float
    discount_price: float | None
    sizes: List[str]
    stock: int
    image: str | None


class CartItemResult(BaseModel):
    """Cart item information."""
    cart_item_id: str
    product_id: str
    name: str
    size: str
    quantity: int
    price: float
    subtotal: float


class CartSummary(BaseModel):
    """Cart summary with items and total."""
    items: List[CartItemResult]
    total: float
    item_count: int


class OrderDraft(BaseModel):
    """Order draft information."""
    total_amount: float
    item_count: int
    next_step: str


# ============================================================
# E-commerce Function Tools
# ============================================================

@function_tool
def search_products(
    ctx: RunContextWrapper[Any],
    query: str = "",
    category: str = "",
    min_price: float = 0,
    max_price: float = 10000,
    size: str = ""
) -> List[Dict]:
    """Search for products based on filters.

    Args:
        query: Search text to match product name or description.
        category: Filter by category (e.g., "clothing", "electronics").
        min_price: Minimum price filter.
        max_price: Maximum price filter.
        size: Filter by available size (e.g., "S", "M", "L", "XL").

    Returns:
        List of matching products with details.
    """
    db: Session = ctx.context.get("db")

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


@function_tool
def get_product_details(ctx: RunContextWrapper[Any], product_id: str) -> Dict:
    """Get detailed information about a specific product.

    Args:
        product_id: The unique product identifier.

    Returns:
        Complete product information including images, sizes, and availability.
    """
    db: Session = ctx.context.get("db")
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


@function_tool
def add_to_cart(
    ctx: RunContextWrapper[Any],
    product_id: str,
    quantity: int,
    size: str
) -> Dict:
    """Add a product to the user's shopping cart.

    Args:
        product_id: The product to add.
        quantity: Number of items to add (must be positive).
        size: Selected size (e.g., "S", "M", "L", "XL").

    Returns:
        Success status and confirmation message.
    """
    db: Session = ctx.context.get("db")
    user_id = ctx.context.get("user_id")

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
        "message": f"Added {quantity} x {product.name} (Size: {size}) to your cart"
    }


@function_tool
def get_cart(ctx: RunContextWrapper[Any]) -> Dict:
    """Get the user's current shopping cart contents.

    Returns:
        Cart items with details and total price.
    """
    db: Session = ctx.context.get("db")
    user_id = ctx.context.get("user_id")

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


@function_tool
def remove_from_cart(ctx: RunContextWrapper[Any], cart_item_id: str) -> Dict:
    """Remove an item from the shopping cart.

    Args:
        cart_item_id: The cart item identifier to remove.

    Returns:
        Success status and confirmation message.
    """
    db: Session = ctx.context.get("db")
    user_id = ctx.context.get("user_id")

    item = db.query(CartItem).filter(
        CartItem.id == cart_item_id,
        CartItem.user_id == user_id
    ).first()

    if not item:
        return {"success": False, "message": "Item not found in cart"}

    product_name = item.product.name
    db.delete(item)
    db.commit()

    return {"success": True, "message": f"Removed {product_name} from your cart"}


@function_tool
def update_cart_quantity(
    ctx: RunContextWrapper[Any],
    cart_item_id: str,
    new_quantity: int
) -> Dict:
    """Update the quantity of an item in the cart.

    Args:
        cart_item_id: The cart item to update.
        new_quantity: New quantity (must be positive).

    Returns:
        Success status and confirmation message.
    """
    db: Session = ctx.context.get("db")
    user_id = ctx.context.get("user_id")

    if new_quantity < 1:
        return {"success": False, "message": "Quantity must be at least 1"}

    item = db.query(CartItem).filter(
        CartItem.id == cart_item_id,
        CartItem.user_id == user_id
    ).first()

    if not item:
        return {"success": False, "message": "Item not found in cart"}

    # Check stock
    if item.product.stock_quantity < new_quantity:
        return {
            "success": False,
            "message": f"Only {item.product.stock_quantity} items available"
        }

    item.quantity = new_quantity
    db.commit()

    return {
        "success": True,
        "message": f"Updated {item.product.name} quantity to {new_quantity}"
    }


@function_tool
def create_order_draft(
    ctx: RunContextWrapper[Any],
    full_name: str,
    phone: str,
    address_line1: str,
    city: str,
    state: str,
    postal_code: str,
    country: str,
    address_line2: str = ""
) -> Dict:
    """Create an order draft with shipping information (payment must be completed manually).

    Args:
        full_name: Recipient's full name.
        phone: Contact phone number.
        address_line1: Street address line 1.
        city: City name.
        state: State or province.
        postal_code: ZIP or postal code.
        country: Country name.
        address_line2: Street address line 2 (optional).

    Returns:
        Order draft summary and next steps.
    """
    db: Session = ctx.context.get("db")
    user_id = ctx.context.get("user_id")

    # Get cart items
    cart_items = db.query(CartItem).filter(CartItem.user_id == user_id).all()

    if not cart_items:
        return {"success": False, "message": "Cart is empty"}

    # Calculate total
    total = 0
    for item in cart_items:
        product = item.product
        price = float(product.discount_price or product.price)
        total += price * item.quantity

    # Store shipping info in context for later order creation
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

    ctx.context["pending_order"] = {
        "shipping_address": shipping_address,
        "total_amount": total,
        "item_count": len(cart_items)
    }

    return {
        "success": True,
        "total_amount": total,
        "item_count": len(cart_items),
        "next_step": "Your order is ready! Please proceed to the payment page to complete your purchase. I cannot process payments, but I've prepared everything for you. You can pay via Stripe or Cash on Delivery."
    }
