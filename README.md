Pharmacy Inventory & Prescription Management System

Project Overview

The Pharmacy Inventory & Prescription Management System is a backend REST API built using FastAPI. It helps pharmacies manage medicines, prescriptions, customer orders, inventory, and reporting while ensuring secure authentication and role-based authorization.

The application provides JWT authentication, inventory management, prescription verification, automated stock updates, business rule validation, reporting, and comprehensive API documentation through Swagger UI.

Technologies Used

* Python 3.9+
* FastAPI
* SQLAlchemy
* SQLite
* Pydantic
* JWT Authentication
* Passlib (bcrypt)
* Uvicorn
* Pytest

Project Structure

```text
pharmacy_inventory_prescription_management_system/

│── app/
│   ├── routers/
│   │   ├── auth.py
│   │   ├── medicines.py
│   │   ├── prescriptions.py
│   │   ├── orders.py
│   │   └── reports.py
│   │
│   ├── config.py
│   ├── database.py
│   ├── dependencies.py
│   ├── main.py
│   ├── models.py
│   ├── oauth2.py
│   ├── schemas.py
│   └── utils.py
│
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_medicines.py
│   ├── test_prescriptions.py
│   ├── test_orders.py
│   └── test_reports.py
│
├── requirements.txt
├── README.md
├── .gitignore
└── pharmacy.db
```

Installation

Clone the repository

```bash
git clone <repository-url>
```

Navigate to the project

```bash
cd pharmacy_inventory_prescription_management_system
```

Create a virtual environment

Windows

```bash
python -m venv venv
```

Activate the virtual environment

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the application

```bash
uvicorn app.main:app --reload
```

Application URL

```
http://127.0.0.1:8000
```

Swagger Documentation

```
http://127.0.0.1:8000/docs
```

ReDoc Documentation

```
http://127.0.0.1:8000/redoc
```

Authentication

The application uses JWT Authentication.

Supported Roles

* Admin
* Pharmacist
* Customer

Authentication APIs

POST /auth/register

Registers a new user.

POST /auth/login

Authenticates a user and returns a JWT access token.

Medicine Management APIs

POST /medicines

Create a medicine.

GET /medicines

Retrieve all medicines.

GET /medicines/{medicine_id}

Retrieve a medicine by ID.

PUT /medicines/{medicine_id}

Update medicine details.

DELETE /medicines/{medicine_id}

Delete a medicine.

Prescription Management APIs

POST /prescriptions

Create a prescription.

GET /prescriptions

Retrieve all prescriptions.

GET /prescriptions/{prescription_id}

Retrieve prescription by ID.

PUT /prescriptions/{prescription_id}

Update prescription information.

Order Management APIs

POST /orders

Create a medicine order.

GET /orders

Retrieve all orders.

GET /orders/{order_id}

Retrieve an order by ID.

Reports APIs

GET /reports/medicines/search

Search medicines by medicine name or batch number.

GET /reports/medicines/low-stock

Retrieve medicines with low stock.

GET /reports/medicines/nearing-expiry

Retrieve medicines nearing expiry.

GET /reports/customer/orders

Retrieve customer order history.

Medicine Fields

* medicine_name
* batch_number
* manufacturer
* expiry_date
* unit_price
* stock_quantity

Prescription Fields

* customer_id
* doctor_name
* prescription_date
* status

Prescription Status

* Pending
* Verified
* Dispensed

Order Fields

* prescription_id
* medicine_id
* quantity
* total_amount
* payment_status

Payment Status

* Pending
* Paid
* Cancelled

Business Rules

* Batch number must be unique.
* Quantity must be greater than zero.
* Expired medicines cannot be sold.
* Medicines cannot be ordered if stock is insufficient.
* Prescription must be verified before dispensing medicines.
* Stock quantity is reduced automatically after a successful order.
* Total amount is calculated automatically.
* Customers can only access their own prescriptions and orders.
* Admin has full access to all modules.
* Pharmacists can manage medicines, prescriptions, and orders.
* JWT authentication is required for protected endpoints.

Pagination

The application supports pagination using:

* page
* limit

Search Features

* Search medicines by name.
* Search medicines by batch number.
* View medicines nearing expiry.
* View low-stock medicines.
* View customer order history.

Testing

Run all test cases

```bash
pytest -v
```

The project includes automated test cases for:

* Authentication
* Medicines
* Prescriptions
* Orders
* Reports

Features

* JWT Authentication
* Role-Based Authorization
* Medicine Inventory Management
* Prescription Management
* Order Processing
* Automatic Stock Management
* Expiry Validation
* Prescription Verification
* Search Functionality
* Reports
* Pagination
* Input Validation
* RESTful API Design
* Swagger Documentation
* Automated Testing

Future Enhancements

* Email notifications
* Barcode integration
* Medicine image upload
* Payment gateway integration
* Invoice generation
* Dashboard analytics
* Audit logging
* Multi-branch pharmacy support
* Inventory forecasting
* SMS notifications

Author
Tharun
