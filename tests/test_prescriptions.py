from datetime import date, timedelta


def admin_header(token):
    return {"Authorization": f"Bearer {token}"}


def customer_header(token):
    return {"Authorization": f"Bearer {token}"}


def create_customer(client):
    client.post(
        "/auth/register",
        json={
            "username": "customer1",
            "email": "customer1@gmail.com",
            "password": "customer123",
            "role": "Customer",
        },
    )

    login = client.post(
        "/auth/login",
        json={
            "email": "customer1@gmail.com",
            "password": "customer123",
        },
    )

    return login.json()["access_token"]


def get_customer_id(client, customer_token):
    response = client.get(
        "/prescriptions",
        headers=customer_header(customer_token),
    )

    if response.status_code == 200:
        return 2

    return 2


def create_prescription(client, admin_token, customer_id):

    response = client.post(
        "/prescriptions",
        json={
            "customer_id": customer_id,
            "doctor_name": "Dr. John",
            "prescription_date": date.today().isoformat(),
            "status": "Pending",
        },
        headers=admin_header(admin_token),
    )

    return response


def test_create_prescription(client, admin_token):

    customer_token = create_customer(client)

    customer_id = 2

    response = create_prescription(
        client,
        admin_token,
        customer_id,
    )

    assert response.status_code == 201


def test_get_all_prescriptions(client, admin_token):

    create_customer(client)

    create_prescription(client, admin_token, 2)

    response = client.get(
        "/prescriptions",
        headers=admin_header(admin_token),
    )

    assert response.status_code == 200


def test_get_prescription_by_id(client, admin_token):

    create_customer(client)

    prescription = create_prescription(
        client,
        admin_token,
        2,
    ).json()

    response = client.get(
        f"/prescriptions/{prescription['id']}",
        headers=admin_header(admin_token),
    )

    assert response.status_code == 200


def test_update_prescription(client, admin_token):

    create_customer(client)

    prescription = create_prescription(
        client,
        admin_token,
        2,
    ).json()

    response = client.put(
        f"/prescriptions/{prescription['id']}",
        json={
            "status": "Verified"
        },
        headers=admin_header(admin_token),
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Verified"


def test_invalid_status(client, admin_token):

    create_customer(client)

    prescription = create_prescription(
        client,
        admin_token,
        2,
    ).json()

    response = client.put(
        f"/prescriptions/{prescription['id']}",
        json={
            "status": "ABC"
        },
        headers=admin_header(admin_token),
    )

    assert response.status_code == 400