from app.database import SessionLocal
from app.models.user import User
from passlib.context import CryptContext
import uuid

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

db = SessionLocal()

# Check if user already exists
existing_user = db.query(User).filter(User.email == "test@example.com").first()

if existing_user:
    print(f"User already exists: {existing_user.email}")
else:
    # Create test user
    user = User(
        id=uuid.uuid4(),
        email="test@example.com",
        full_name="Test User",
        phone="1234567890",
        hashed_password=pwd_context.hash("password123"),
        is_active=True
    )

    db.add(user)
    db.commit()
    print(f"✓ User created successfully!")
    print(f"  Email: {user.email}")
    print(f"  Password: password123")

db.close()
