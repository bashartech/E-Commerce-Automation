import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.services.redis_service import redis_service
from main import app
import os

# Use test database
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/ecommerce_test"
)

# Create test engine
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Create test database tables before tests and drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a new database session for each test."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database session override."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture(scope="session", autouse=True)
def setup_redis():
    """Connect to Redis before tests."""
    redis_service.connect()
    yield
    redis_service.disconnect()


@pytest.fixture(scope="function")
def clean_redis():
    """Clean Redis keys before each test."""
    if redis_service.client:
        # Clean test-related keys
        for key in redis_service.client.scan_iter("login_attempts:*"):
            redis_service.client.delete(key)
        for key in redis_service.client.scan_iter("account_locked:*"):
            redis_service.client.delete(key)
        for key in redis_service.client.scan_iter("refresh_token:*"):
            redis_service.client.delete(key)
    yield


@pytest.fixture
def test_user_data():
    """Sample user data for testing."""
    return {
        "email": "test@example.com",
        "password": "TestPass123!",
        "full_name": "Test User",
        "phone": "+1234567890"
    }


@pytest.fixture
def test_user_weak_password():
    """Sample user data with weak password."""
    return {
        "email": "weak@example.com",
        "password": "weak",
        "full_name": "Weak Password User"
    }
