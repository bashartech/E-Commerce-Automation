import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.product import Product
import uuid

def seed_products():
    db = SessionLocal()

    products = [
        {
            "name": "Classic White T-Shirt",
            "description": "Premium cotton t-shirt with a comfortable fit. Perfect for everyday wear.",
            "category": "Men",
            "price": 29.99,
            "discount_price": 24.99,
            "images": ["https://images.unsplash.com/photo-1521572163474-6864f9cf17ab"],
            "sizes": ["S", "M", "L", "XL", "XXL"],
            "stock_quantity": 100,
            "is_available": True
        },
        {
            "name": "Slim Fit Jeans",
            "description": "Modern slim fit jeans with stretch fabric for comfort and style.",
            "category": "Men",
            "price": 79.99,
            "discount_price": 59.99,
            "images": ["https://images.unsplash.com/photo-1542272604-787c3835535d"],
            "sizes": ["28", "30", "32", "34", "36"],
            "stock_quantity": 75,
            "is_available": True
        },
        {
            "name": "Summer Floral Dress",
            "description": "Beautiful floral print dress perfect for summer occasions.",
            "category": "Women",
            "price": 89.99,
            "discount_price": None,
            "images": ["https://images.unsplash.com/photo-1595777457583-95e059d581b8"],
            "sizes": ["XS", "S", "M", "L", "XL"],
            "stock_quantity": 50,
            "is_available": True
        },
        {
            "name": "Leather Jacket",
            "description": "Genuine leather jacket with classic design. A timeless wardrobe essential.",
            "category": "Men",
            "price": 299.99,
            "discount_price": 249.99,
            "images": ["https://images.unsplash.com/photo-1551028719-00167b16eac5"],
            "sizes": ["S", "M", "L", "XL"],
            "stock_quantity": 30,
            "is_available": True
        },
        {
            "name": "Running Shoes",
            "description": "Lightweight running shoes with excellent cushioning and support.",
            "category": "Shoes",
            "price": 129.99,
            "discount_price": 99.99,
            "images": ["https://images.unsplash.com/photo-1542291026-7eec264c27ff"],
            "sizes": ["7", "8", "9", "10", "11", "12"],
            "stock_quantity": 60,
            "is_available": True
        },
        {
            "name": "Casual Sneakers",
            "description": "Comfortable casual sneakers for everyday wear.",
            "category": "Shoes",
            "price": 69.99,
            "discount_price": None,
            "images": ["https://images.unsplash.com/photo-1549298916-b41d501d3772"],
            "sizes": ["7", "8", "9", "10", "11", "12"],
            "stock_quantity": 80,
            "is_available": True
        },
        {
            "name": "Yoga Pants",
            "description": "High-waisted yoga pants with moisture-wicking fabric.",
            "category": "Women",
            "price": 49.99,
            "discount_price": 39.99,
            "images": ["https://images.unsplash.com/photo-1506629082955-511b1aa562c8"],
            "sizes": ["XS", "S", "M", "L", "XL"],
            "stock_quantity": 90,
            "is_available": True
        },
        {
            "name": "Hoodie Sweatshirt",
            "description": "Cozy hoodie sweatshirt perfect for cool weather.",
            "category": "Men",
            "price": 59.99,
            "discount_price": None,
            "images": ["https://images.unsplash.com/photo-1556821840-3a63f95609a7"],
            "sizes": ["S", "M", "L", "XL", "XXL"],
            "stock_quantity": 70,
            "is_available": True
        }
    ]

    for product_data in products:
        product = Product(**product_data)
        db.add(product)

    db.commit()
    print(f"Successfully added {len(products)} products to the database!")
    db.close()

if __name__ == "__main__":
    seed_products()
