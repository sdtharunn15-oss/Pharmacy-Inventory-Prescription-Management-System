from datetime import date, timedelta


def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


def create_customer(client):
    client.post(
        "/auth/register",
        json={
            "username": "customer",
            "email": "customer@gmail.com",
            "password": "customer123",
            "role": "Customer"
        }
    )


def create_medicine(client, admin_token):
    return client.post(
        "/medicines",
        json={
            "medicine_name": "Paracetamol",
            "batch_number": "REP001",
            "manufacturer": "ABC Pharma",
            "expiry_date": (date.today() + timedelta(days=20)).isoformat(),
            "unit_price": 20,
            "stock_quantity": 5
        },
        headers=admin_headers(admin_token)
    ).json()


def create_prescription(client, admin_token):
    return client.post(
        "/prescriptions",
        json={
            "customer_id": 2,
            "doctor_name": "Dr John",
            "prescription_date": date.today().isoformat(),
            "status": "Verified"
        },
        headers=admin_headers(admin_token)
    ).json()


def create_order(client, admin_token):
    medicine = create_medicine(client, admin_token)
    prescription = create_prescription(client, admin_token)

    return client.post(
        "/orders",
        json={
            "prescription_id": prescription["id"],
            "medicine_id": medicine["id"],
            "quantity": 2
        },
        headers=admin_headers(admin_token)
    )


def test_search_medicine(client, admin_token):
    create_customer(client)
    create_medicine(client, admin_token)

    response = client.get(
        "/reports/medicines/search?keyword=Para",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200


def test_low_stock_report(client, admin_token):
    create_customer(client)
    create_medicine(client, admin_token)

    response = client.get(
        "/reports/medicines/low-stock",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200


def test_nearing_expiry_report(client, admin_token):
    create_customer(client)
    create_medicine(client, admin_token)

    response = client.get(
        "/reports/medicines/nearing-expiry",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200


def test_customer_order_history(client, admin_token):
    create_customer(client)
    create_order(client, admin_token)

    response = client.get(
        "/reports/customer/orders",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200


def test_search_with_pagination(client, admin_token):
    create_customer(client)
    create_medicine(client, admin_token)

    response = client.get(
        "/reports/medicines/search?keyword=Para&page=1&limit=10",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200