from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from app.database import get_db
from app.models.cart import CartItem
from app.models.product import Product
from app.middleware.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/cart", tags=["Cart"])

class AddToCartRequest(BaseModel):
    product_id: str
    quantity: int
    selected_size: str

class UpdateCartRequest(BaseModel):
    quantity: int

class CartItemResponse(BaseModel):
    id: str
    product_id: str
    product_name: str
    product_image: str
    price: float
    quantity: int
    selected_size: str
    subtotal: float

@router.post("/add")
def add_to_cart(
    request: AddToCartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(Product.id == request.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if not product.is_available:
        raise HTTPException(status_code=400, detail="Product is not available")

    if request.quantity > product.stock_quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")

    existing_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id == request.product_id,
        CartItem.selected_size == request.selected_size
    ).first()

    if existing_item:
        existing_item.quantity += request.quantity
        if existing_item.quantity > product.stock_quantity:
            raise HTTPException(status_code=400, detail="Insufficient stock")
    else:
        new_item = CartItem(
            user_id=current_user.id,
            product_id=request.product_id,
            quantity=request.quantity,
            selected_size=request.selected_size
        )
        db.add(new_item)

    db.commit()
    return {"message": "Item added to cart"}

@router.get("/", response_model=List[CartItemResponse])
def get_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()

    response = []
    for item in cart_items:
        product = item.product
        price = float(product.discount_price or product.price)
        response.append(CartItemResponse(
            id=str(item.id),
            product_id=str(product.id),
            product_name=product.name,
            product_image=product.images[0] if product.images else "",
            price=price,
            quantity=item.quantity,
            selected_size=item.selected_size,
            subtotal=price * item.quantity
        ))

    return response

@router.put("/{item_id}")
def update_cart_item(
    item_id: str,
    request: UpdateCartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.user_id == current_user.id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")

    product = item.product
    if request.quantity > product.stock_quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")

    if request.quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be greater than 0")

    item.quantity = request.quantity
    db.commit()

    return {"message": "Cart item updated"}

@router.delete("/{item_id}")
def remove_from_cart(
    item_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.user_id == current_user.id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")

    db.delete(item)
    db.commit()
    return {"message": "Item removed from cart"}

@router.delete("/")
def clear_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db.query(CartItem).filter(CartItem.user_id == current_user.id).delete()
    db.commit()
    return {"message": "Cart cleared"}
