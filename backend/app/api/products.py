from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List
from pydantic import BaseModel
from app.database import get_db
from app.models.product import Product
from app.middleware.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/products", tags=["Products"])

class ProductResponse(BaseModel):
    id: str
    name: str
    description: str
    category: str
    price: float
    discount_price: float | None
    images: List[str]
    sizes: List[str]
    stock_quantity: int
    is_available: bool

    class Config:
        from_attributes = True

class CreateProductRequest(BaseModel):
    name: str
    description: str
    category: str
    price: float
    discount_price: float | None = None
    images: List[str]
    sizes: List[str]
    stock_quantity: int
    is_available: bool = True

class UpdateProductRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    category: str | None = None
    price: float | None = None
    discount_price: float | None = None
    images: List[str] | None = None
    sizes: List[str] | None = None
    stock_quantity: int | None = None
    is_available: bool | None = None

@router.get("/", response_model=List[ProductResponse])
def get_products(
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    size: str | None = None,
    search: str | None = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    query = db.query(Product).filter(Product.is_available == True)

    if category:
        query = query.filter(Product.category == category)

    if min_price:
        query = query.filter(Product.price >= min_price)

    if max_price:
        query = query.filter(Product.price <= max_price)

    if size:
        query = query.filter(Product.sizes.contains([size]))

    if search:
        query = query.filter(
            or_(
                Product.name.ilike(f"%{search}%"),
                Product.description.ilike(f"%{search}%")
            )
        )

    products = query.offset(skip).limit(limit).all()

    return [
        ProductResponse(
            id=str(product.id),
            name=product.name,
            description=product.description,
            category=product.category,
            price=float(product.price),
            discount_price=float(product.discount_price) if product.discount_price else None,
            images=product.images,
            sizes=product.sizes,
            stock_quantity=product.stock_quantity,
            is_available=product.is_available
        )
        for product in products
    ]

@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: str, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return ProductResponse(
        id=str(product.id),
        name=product.name,
        description=product.description,
        category=product.category,
        price=float(product.price),
        discount_price=float(product.discount_price) if product.discount_price else None,
        images=product.images,
        sizes=product.sizes,
        stock_quantity=product.stock_quantity,
        is_available=product.is_available
    )

@router.post("/", response_model=ProductResponse)
def create_product(
    request: CreateProductRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new product (admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")

    product = Product(
        name=request.name,
        description=request.description,
        category=request.category,
        price=request.price,
        discount_price=request.discount_price,
        images=request.images,
        sizes=request.sizes,
        stock_quantity=request.stock_quantity,
        is_available=request.is_available
    )
    db.add(product)
    db.commit()
    db.refresh(product)

    return ProductResponse(
        id=str(product.id),
        name=product.name,
        description=product.description,
        category=product.category,
        price=float(product.price),
        discount_price=float(product.discount_price) if product.discount_price else None,
        images=product.images,
        sizes=product.sizes,
        stock_quantity=product.stock_quantity,
        is_available=product.is_available
    )

@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: str,
    request: UpdateProductRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a product (admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")

    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if request.name is not None:
        product.name = request.name
    if request.description is not None:
        product.description = request.description
    if request.category is not None:
        product.category = request.category
    if request.price is not None:
        product.price = request.price
    if request.discount_price is not None:
        product.discount_price = request.discount_price
    if request.images is not None:
        product.images = request.images
    if request.sizes is not None:
        product.sizes = request.sizes
    if request.stock_quantity is not None:
        product.stock_quantity = request.stock_quantity
    if request.is_available is not None:
        product.is_available = request.is_available

    db.commit()
    db.refresh(product)

    return ProductResponse(
        id=str(product.id),
        name=product.name,
        description=product.description,
        category=product.category,
        price=float(product.price),
        discount_price=float(product.discount_price) if product.discount_price else None,
        images=product.images,
        sizes=product.sizes,
        stock_quantity=product.stock_quantity,
        is_available=product.is_available
    )

@router.delete("/{product_id}")
def delete_product(
    product_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a product (admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")

    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()

    return {"message": "Product deleted successfully"}

@router.get("/admin/all", response_model=List[ProductResponse])
def get_all_products_admin(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all products including unavailable ones (admin only)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")

    products = db.query(Product).all()

    return [
        ProductResponse(
            id=str(product.id),
            name=product.name,
            description=product.description,
            category=product.category,
            price=float(product.price),
            discount_price=float(product.discount_price) if product.discount_price else None,
            images=product.images,
            sizes=product.sizes,
            stock_quantity=product.stock_quantity,
            is_available=product.is_available
        )
        for product in products
    ]
