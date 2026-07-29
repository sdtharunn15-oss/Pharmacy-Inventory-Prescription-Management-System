def test_register(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "test@gmail.com",
            "password": "password123",
            "role": "Customer",
        },
    )

    assert response.status_code == 201


def test_login(client):
    client.post(
        "/auth/register",
        json={
            "username": "loginuser",
            "email": "login@gmail.com",
            "password": "password123",
            "role": "Customer",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "login@gmail.com",
            "password": "password123",
        },
    )

    assert response.status_code == 200
    assert "access_token" in response.json()