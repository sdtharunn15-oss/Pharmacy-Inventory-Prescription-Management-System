import os
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite:///./test_pharmacy.db"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    with TestClient(app) as c:
        yield c


@pytest.fixture()
def admin_token(client):
    client.post(
        "/auth/register",
        json={
            "username": "admin",
            "email": "admin@gmail.com",
            "password": "admin123",
            "role": "Admin",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "admin@gmail.com",
            "password": "admin123",
        },
    )

    return response.json()["access_token"]


@pytest.fixture()
def pharmacist_token(client):
    client.post(
        "/auth/register",
        json={
            "username": "pharmacist",
            "email": "pharmacist@gmail.com",
            "password": "pharma123",
            "role": "Pharmacist",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "pharmacist@gmail.com",
            "password": "pharma123",
        },
    )

    return response.json()["access_token"]


@pytest.fixture()
def customer_token(client):
    client.post(
        "/auth/register",
        json={
            "username": "customer",
            "email": "customer@gmail.com",
            "password": "customer123",
            "role": "Customer",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "customer@gmail.com",
            "password": "customer123",
        },
    )

    return response.json()["access_token"]


@pytest.fixture()
def auth_headers(admin_token):
    return {
        "Authorization": f"Bearer {admin_token}"
    }


@pytest.fixture()
def pharmacist_headers(pharmacist_token):
    return {
        "Authorization": f"Bearer {pharmacist_token}"
    }


@pytest.fixture()
def customer_headers(customer_token):
    return {
        "Authorization": f"Bearer {customer_token}"
    }