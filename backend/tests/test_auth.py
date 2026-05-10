import pytest
from faker import Faker

fake = Faker()


@pytest.mark.auth
@pytest.mark.unit
class TestSignup:
    """Test user signup functionality."""

    def test_signup_success(self, client, db_session, clean_redis):
        """Test successful user signup."""
        user_data = {
            "email": fake.email(),
            "password": "SecurePass123!",
            "full_name": fake.name(),
            "phone": fake.phone_number()
        }

        response = client.post("/api/auth/signup", json=user_data)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["email"] == user_data["email"]
        assert data["user"]["full_name"] == user_data["full_name"]

    def test_signup_weak_password(self, client, clean_redis):
        """Test signup with weak password fails."""
        user_data = {
            "email": fake.email(),
            "password": "weak",
            "full_name": fake.name()
        }

        response = client.post("/api/auth/signup", json=user_data)

        assert response.status_code == 422
        data = response.json()
        assert "detail" in data
        assert any("password" in str(error).lower() for error in data["detail"])

    def test_signup_no_uppercase(self, client, clean_redis):
        """Test signup fails without uppercase letter."""
        user_data = {
            "email": fake.email(),
            "password": "securepass123!",
            "full_name": fake.name()
        }

        response = client.post("/api/auth/signup", json=user_data)

        assert response.status_code == 422

    def test_signup_no_lowercase(self, client, clean_redis):
        """Test signup fails without lowercase letter."""
        user_data = {
            "email": fake.email(),
            "password": "SECUREPASS123!",
            "full_name": fake.name()
        }

        response = client.post("/api/auth/signup", json=user_data)

        assert response.status_code == 422

    def test_signup_no_number(self, client, clean_redis):
        """Test signup fails without number."""
        user_data = {
            "email": fake.email(),
            "password": "SecurePass!",
            "full_name": fake.name()
        }

        response = client.post("/api/auth/signup", json=user_data)

        assert response.status_code == 422

    def test_signup_no_special_char(self, client, clean_redis):
        """Test signup fails without special character."""
        user_data = {
            "email": fake.email(),
            "password": "SecurePass123",
            "full_name": fake.name()
        }

        response = client.post("/api/auth/signup", json=user_data)

        assert response.status_code == 422

    def test_signup_duplicate_email(self, client, db_session, clean_redis):
        """Test signup with duplicate email fails."""
        user_data = {
            "email": "duplicate@example.com",
            "password": "SecurePass123!",
            "full_name": fake.name()
        }

        # First signup
        response1 = client.post("/api/auth/signup", json=user_data)
        assert response1.status_code == 200

        # Second signup with same email
        response2 = client.post("/api/auth/signup", json=user_data)
        assert response2.status_code == 400
        assert "already registered" in response2.json()["detail"].lower()


@pytest.mark.auth
@pytest.mark.unit
class TestLogin:
    """Test user login functionality."""

    def test_login_success(self, client, db_session, clean_redis):
        """Test successful login."""
        # Create user
        user_data = {
            "email": fake.email(),
            "password": "SecurePass123!",
            "full_name": fake.name()
        }
        client.post("/api/auth/signup", json=user_data)

        # Login
        login_data = {
            "email": user_data["email"],
            "password": user_data["password"]
        }
        response = client.post("/api/auth/login", json=login_data)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["user"]["email"] == user_data["email"]

    def test_login_invalid_email(self, client, clean_redis):
        """Test login with non-existent email."""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "SecurePass123!"
        }

        response = client.post("/api/auth/login", json=login_data)

        assert response.status_code == 401
        assert "invalid" in response.json()["detail"].lower()

    def test_login_invalid_password(self, client, db_session, clean_redis):
        """Test login with wrong password."""
        # Create user
        user_data = {
            "email": fake.email(),
            "password": "SecurePass123!",
            "full_name": fake.name()
        }
        client.post("/api/auth/signup", json=user_data)

        # Login with wrong password
        login_data = {
            "email": user_data["email"],
            "password": "WrongPass123!"
        }
        response = client.post("/api/auth/login", json=login_data)

        assert response.status_code == 401
        assert "invalid" in response.json()["detail"].lower()


@pytest.mark.auth
@pytest.mark.security
class TestAccountLockout:
    """Test account lockout after failed login attempts."""

    def test_account_lockout_after_5_attempts(self, client, db_session, clean_redis):
        """Test account locks after 5 failed login attempts."""
        # Create user
        user_data = {
            "email": fake.email(),
            "password": "SecurePass123!",
            "full_name": fake.name()
        }
        client.post("/api/auth/signup", json=user_data)

        # Make 5 failed login attempts
        login_data = {
            "email": user_data["email"],
            "password": "WrongPass123!"
        }

        for i in range(5):
            response = client.post("/api/auth/login", json=login_data)
            assert response.status_code == 401

        # 6th attempt should be blocked
        response = client.post("/api/auth/login", json=login_data)
        assert response.status_code == 403
        assert "locked" in response.json()["detail"].lower()

    def test_successful_login_resets_attempts(self, client, db_session, clean_redis):
        """Test successful login resets failed attempt counter."""
        # Create user
        user_data = {
            "email": fake.email(),
            "password": "SecurePass123!",
            "full_name": fake.name()
        }
        client.post("/api/auth/signup", json=user_data)

        # Make 2 failed attempts
        wrong_login = {
            "email": user_data["email"],
            "password": "WrongPass123!"
        }
        client.post("/api/auth/login", json=wrong_login)
        client.post("/api/auth/login", json=wrong_login)

        # Successful login
        correct_login = {
            "email": user_data["email"],
            "password": user_data["password"]
        }
        response = client.post("/api/auth/login", json=correct_login)
        assert response.status_code == 200

        # Should be able to make 5 more failed attempts
        for i in range(5):
            response = client.post("/api/auth/login", json=wrong_login)
            assert response.status_code == 401


@pytest.mark.auth
@pytest.mark.unit
class TestTokenRefresh:
    """Test token refresh functionality."""

    def test_refresh_token_success(self, client, db_session, clean_redis):
        """Test successful token refresh."""
        # Create user and login
        user_data = {
            "email": fake.email(),
            "password": "SecurePass123!",
            "full_name": fake.name()
        }
        signup_response = client.post("/api/auth/signup", json=user_data)
        refresh_token = signup_response.json()["refresh_token"]

        # Refresh token
        response = client.post(
            "/api/auth/refresh",
            json={"refresh_token": refresh_token}
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["refresh_token"] != refresh_token  # Token rotation

    def test_refresh_with_invalid_token(self, client, clean_redis):
        """Test refresh with invalid token fails."""
        response = client.post(
            "/api/auth/refresh",
            json={"refresh_token": "invalid_token"}
        )

        assert response.status_code == 401


@pytest.mark.auth
@pytest.mark.unit
class TestLogout:
    """Test logout functionality."""

    def test_logout_success(self, client, db_session, clean_redis):
        """Test successful logout."""
        # Create user and login
        user_data = {
            "email": fake.email(),
            "password": "SecurePass123!",
            "full_name": fake.name()
        }
        signup_response = client.post("/api/auth/signup", json=user_data)
        refresh_token = signup_response.json()["refresh_token"]

        # Logout
        response = client.post(
            "/api/auth/logout",
            json={"refresh_token": refresh_token}
        )

        assert response.status_code == 200
        assert "logged out" in response.json()["message"].lower()

        # Try to use the same refresh token (should fail)
        refresh_response = client.post(
            "/api/auth/refresh",
            json={"refresh_token": refresh_token}
        )
        assert refresh_response.status_code == 401
