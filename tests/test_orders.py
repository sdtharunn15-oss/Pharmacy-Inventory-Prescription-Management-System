from datetime import date, timedelta


def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


def register_customer(client):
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
    response = client.post(
        "/medicines",
        json={
            "medicine_name": "Paracetamol",
            "batch_number": "MED001",
            "manufacturer": "ABC Pharma",
            "expiry_date": (date.today() + timedelta(days=365)).isoformat(),
            "unit_price": 25,
            "stock_quantity": 100
        },
        headers=admin_headers(admin_token)
    )

    return response.json()


def create_prescription(client, admin_token):
    response = client.post(
        "/prescriptions",
        json={
            "customer_id": 2,
            "doctor_name": "Dr John",
            "prescription_date": date.today().isoformat(),
            "status": "Verified"
        },
        headers=admin_headers(admin_token)
    )

    return response.json()


def test_create_order(client, admin_token):

    register_customer(client)

    medicine = create_medicine(client, admin_token)

    prescription = create_prescription(client, admin_token)

    response = client.post(
        "/orders",
        json={
            "prescription_id": prescription["id"],
            "medicine_id": medicine["id"],
            "quantity": 2
        },
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 201


def test_get_orders(client, admin_token):

    register_customer(client)

    medicine = create_medicine(client, admin_token)

    prescription = create_prescription(client, admin_token)

    client.post(
        "/orders",
        json={
            "prescription_id": prescription["id"],
            "medicine_id": medicine["id"],
            "quantity": 2
        },
        headers=admin_headers(admin_token)
    )

    response = client.get(
        "/orders",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200


def test_get_order_by_id(client, admin_token):

    register_customer(client)

    medicine = create_medicine(client, admin_token)

    prescription = create_prescription(client, admin_token)

    order = client.post(
        "/orders",
        json={
            "prescription_id": prescription["id"],
            "medicine_id": medicine["id"],
            "quantity": 2
        },
        headers=admin_headers(admin_token)
    ).json()

    response = client.get(
        f"/orders/{order['id']}",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200


def test_insufficient_stock(client, admin_token):

    register_customer(client)

    medicine = create_medicine(client, admin_token)

    prescription = create_prescription(client, admin_token)

    response = client.post(
        "/orders",
        json={
            "prescription_id": prescription["id"],
            "medicine_id": medicine["id"],
            "quantity": 500
        },
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 400


def test_unverified_prescription(client, admin_token):

    register_customer(client)

    medicine = create_medicine(client, admin_token)

    prescription = client.post(
        "/prescriptions",
        json={
            "customer_id": 2,
            "doctor_name": "Dr John",
            "prescription_date": date.today().isoformat(),
            "status": "Pending"
        },
        headers=admin_headers(admin_token)
    ).json()

    response = client.post(
        "/orders",
        json={
            "prescription_id": prescription["id"],
            "medicine_id": medicine["id"],
            "quantity": 2
        },
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 400


def test_expired_medicine(client, admin_token):

    register_customer(client)

    medicine = client.post(
        "/medicines",
        json={
            "medicine_name": "Expired Tablet",
            "batch_number": "EXP001",
            "manufacturer": "ABC",
            "expiry_date": (date.today() - timedelta(days=1)).isoformat(),
            "unit_price": 50,
            "stock_quantity": 100
        },
        headers=admin_headers(admin_token)
    ).json()

    prescription = create_prescription(client, admin_token)

    response = client.post(
        "/orders",
        json={
            "prescription_id": prescription["id"],
            "medicine_id": medicine["id"],
            "quantity": 1
        },
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 400