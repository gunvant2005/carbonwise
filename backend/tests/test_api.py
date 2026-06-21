import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import get_db
from app.models.models import Base

# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "CarbonTrace API" in response.json()["message"]


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_register_user(client):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test User"
    assert data["email"] == "test@example.com"
    assert "id" in data


def test_register_duplicate_email(client):
    # First registration
    client.post(
        "/api/auth/register",
        json={
            "name": "User 1",
            "email": "duplicate@example.com",
            "password": "password123"
        }
    )

    # Second registration with same email
    response = client.post(
        "/api/auth/register",
        json={
            "name": "User 2",
            "email": "duplicate@example.com",
            "password": "password456"
        }
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


def test_login(client):
    # Register first
    client.post(
        "/api/auth/register",
        json={
            "name": "Login User",
            "email": "login@example.com",
            "password": "password123"
        }
    )

    # Login
    response = client.post(
        "/api/auth/login",
        json={
            "email": "login@example.com",
            "password": "password123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    # Register first
    client.post(
        "/api/auth/register",
        json={
            "name": "Wrong Password User",
            "email": "wrong@example.com",
            "password": "password123"
        }
    )

    # Login with wrong password
    response = client.post(
        "/api/auth/login",
        json={
            "email": "wrong@example.com",
            "password": "wrongpassword"
        }
    )
    assert response.status_code == 401


def test_create_activity(client):
    # Register and login
    register_resp = client.post(
        "/api/auth/register",
        json={
            "name": "Activity User",
            "email": "activity@example.com",
            "password": "password123"
        }
    )
    print("Register resp:", register_resp.status_code, register_resp.text)

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "activity@example.com",
            "password": "password123"
        }
    )
    print("Login resp:", login_response.status_code, login_response.text)
    token = login_response.json()["access_token"]
    
    # Create activity
    response = client.post(
        "/api/activities",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "type": "transport",
            "subtype": "car_petrol",
            "value": 50,
            "unit": "km"
        }
    )
    print("Create activity resp:", response.status_code, response.text)
    assert response.status_code == 201
    data = response.json()
    assert data["type"] == "transport"
    assert float(data["carbon_emission"]) == pytest.approx(10.5, rel=0.01)  # 50 * 0.21


def test_get_emission_summary(client):
    # Register and login
    client.post(
        "/api/auth/register",
        json={
            "name": "Summary User",
            "email": "summary@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "summary@example.com",
            "password": "password123"
        }
    )
    token = login_response.json()["access_token"]

    # Get summary
    response = client.get(
        "/api/emissions/summary",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "total_emission" in data
    assert data["total_emission"] == 0


def test_recommendations(client):
    # Register and login
    client.post(
        "/api/auth/register",
        json={
            "name": "Rec User",
            "email": "rec@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "rec@example.com",
            "password": "password123"
        }
    )
    token = login_response.json()["access_token"]

    # Get recommendations
    response = client.get(
        "/api/recommendations",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
