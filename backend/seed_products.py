from app.database import SessionLocal
from app.models.product import Product
import uuid

db = SessionLocal()

# Check if products already exist
existing_products = db.query(Product).count()

if existing_products > 0:
    print(f"Database already has {existing_products} products")
else:
    products = [
        {
            "name": "Classic White T-Shirt",
            "description": "Comfortable 100% cotton t-shirt, perfect for everyday wear",
            "category": "clothing",
            "price": 29.99,
            "discount_price": 24.99,
            "images": ["https://images.unsplash.com/photo-1521572163474-6864f9cf17ab"],
            "sizes": ["S", "M", "L", "XL"],
            "stock_quantity": 100,
            "is_available": True
        },
        {
            "name": "Blue Denim Jeans",
            "description": "Classic blue denim jeans with comfortable fit",
            "category": "clothing",
            "price": 59.99,
            "discount_price": 49.99,
            "images": ["https://images.unsplash.com/photo-1542272604-787c3835535d"],
            "sizes": ["28", "30", "32", "34", "36"],
            "stock_quantity": 50,
            "is_available": True
        },
        {
            "name": "Black Hoodie",
            "description": "Warm and cozy hoodie for cold weather",
            "category": "clothing",
            "price": 45.00,
            "images": ["https://images.unsplash.com/photo-1556821840-3a63f95609a7"],
            "sizes": ["S", "M", "L", "XL", "XXL"],
            "stock_quantity": 75,
            "is_available": True
        },
        {
            "name": "Running Shoes",
            "description": "Lightweight running shoes with excellent cushioning",
            "category": "footwear",
            "price": 89.99,
            "discount_price": 69.99,
            "images": ["https://images.unsplash.com/photo-1542291026-7eec264c27ff"],
            "sizes": ["7", "8", "9", "10", "11", "12"],
            "stock_quantity": 40,
            "is_available": True
        },
        {
            "name": "Leather Backpack",
            "description": "Stylish leather backpack with multiple compartments",
            "category": "accessories",
            "price": 79.99,
            "images": ["https://images.unsplash.com/photo-1553062407-98eeb64c6a62"],
            "sizes": ["One Size"],
            "stock_quantity": 30,
            "is_available": True
        }
    ]

    for p in products:
        product = Product(id=uuid.uuid4(), **p)
        db.add(product)

    db.commit()
    print(f"Added {len(products)} products to database")

db.close()
