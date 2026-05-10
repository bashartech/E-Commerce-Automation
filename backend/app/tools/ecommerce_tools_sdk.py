"""E-commerce tools for OpenAI Agents SDK."""
from agents import function_tool, RunContextWrapper
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Any, List, Dict
from app.models.product import Product
from app.models.cart import CartItem


@function_tool
def search_products(
    context: RunContextWrapper,
    query: str = "",
    category: str = "",
    min_price: float = 0,
    max_price: float = 10000
) -> List[Dict]:
    """
    Search for products in the store based on filters.

    Args:
        query: Search term to match product name or description
        category: Filter by product category (e.g., "Men", "Women", "Accessories")
        min_price: Minimum price filter
        max_price: Maximum price filter

    Returns:
        List of products with id, name, description, price, sizes, and stock
    """
    db: Session = context.context.get("db")

    # Build query
    db_query = db.query(Product).filter(Product.is_available == True)

    if category:
        db_query = db_query.filter(Product.category == category)

    if min_price > 0:
        db_query = db_query.filter(Product.price >= min_price)

    if max_price < 10000:
        db_query = db_query.filter(Product.price <= max_price)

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
def get_product_details(context: RunContextWrapper, product_id: str) -> Dict:
    """
    Get detailed information about a specific product.

    Args:
        product_id: The ID of the product to retrieve

    Returns:
        Product details including id, name, description, price, sizes, stock, and images
    """
    db: Session = context.context.get("db")

    try:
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
    except Exception as e:
        return {"error": f"Error retrieving product: {str(e)}"}


@function_tool
def get_cart(context: RunContextWrapper) -> Dict:
    """
    Get the user's current shopping cart contents.

    Returns:
        Cart information including items, total price, and item count
    """
    db: Session = context.context.get("db")
    user_id = context.context.get("user_id")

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
def add_to_cart(
    context: RunContextWrapper,
    product_id: str,
    quantity: int,
    size: str
) -> Dict:
    """
    Add a product to the user's shopping cart.

    Args:
        product_id: The ID of the product to add
        quantity: Number of items to add (must be positive)
        size: The size to add (e.g., "7", "8", "9", "M", "L", "XL")

    Returns:
        Success status and message
    """
    db: Session = context.context.get("db")
    user_id = context.context.get("user_id")

    try:
        # Validate product
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return {"success": False, "message": "Product not found"}

        # Validate size
        if size not in product.sizes:
            return {
                "success": False,
                "message": f"Size {size} not available. Available sizes: {', '.join(str(s) for s in product.sizes)}"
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
            "message": f"Added {quantity} x {product.name} (Size: {size}) to cart. Please refresh your cart page in the UI to see it!"
        }
    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "message": f"Error adding to cart: {str(e)}"
        }


@function_tool
def remove_from_cart(context: RunContextWrapper, cart_item_id: str) -> Dict:
    """
    Remove an item from the user's shopping cart.

    Args:
        cart_item_id: The ID of the cart item to remove

    Returns:
        Success status and message
    """
    db: Session = context.context.get("db")
    user_id = context.context.get("user_id")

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


@function_tool
def update_cart_quantity(
    context: RunContextWrapper,
    cart_item_id: str,
    quantity: int
) -> Dict:
    """
    Update the quantity of an item in the cart.

    Args:
        cart_item_id: The ID of the cart item to update
        quantity: New quantity (must be greater than 0)

    Returns:
        Success status and message
    """
    db: Session = context.context.get("db")
    user_id = context.context.get("user_id")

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
