from datetime import date, timedelta


def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


def create_sample_medicine(client, admin_token):
    response = client.post(
        "/medicines",
        json={
            "medicine_name": "Paracetamol",
            "batch_number": "BATCH001",
            "manufacturer": "ABC Pharma",
            "expiry_date": (date.today() + timedelta(days=180)).isoformat(),
            "unit_price": 10.5,
            "stock_quantity": 100
        },
        headers=admin_headers(admin_token)
    )
    return response


def test_create_medicine(client, admin_token):
    response = create_sample_medicine(client, admin_token)
    assert response.status_code == 201


def test_get_all_medicines(client, admin_token):
    create_sample_medicine(client, admin_token)

    response = client.get(
        "/medicines",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_medicine_by_id(client, admin_token):
    medicine = create_sample_medicine(client, admin_token).json()

    response = client.get(
        f"/medicines/{medicine['id']}",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200


def test_update_medicine(client, admin_token):
    medicine = create_sample_medicine(client, admin_token).json()

    response = client.put(
        f"/medicines/{medicine['id']}",
        json={
            "stock_quantity": 250
        },
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200
    assert response.json()["stock_quantity"] == 250


def test_delete_medicine(client, admin_token):
    medicine = create_sample_medicine(client, admin_token).json()

    response = client.delete(
        f"/medicines/{medicine['id']}",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200


def test_duplicate_batch_number(client, admin_token):
    create_sample_medicine(client, admin_token)

    response = client.post(
        "/medicines",
        json={
            "medicine_name": "Crocin",
            "batch_number": "BATCH001",
            "manufacturer": "XYZ Pharma",
            "expiry_date": (date.today() + timedelta(days=180)).isoformat(),
            "unit_price": 15,
            "stock_quantity": 100
        },
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 400


def test_search_medicine(client, admin_token):
    create_sample_medicine(client, admin_token)

    response = client.get(
        "/medicines?search=Para",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200


def test_low_stock_report(client, admin_token):
    response = client.get(
        "/medicines/reports/low-stock",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200


def test_nearing_expiry_report(client, admin_token):
    response = client.get(
        "/medicines/reports/nearing-expiry",
        headers=admin_headers(admin_token)
    )

    assert response.status_code == 200