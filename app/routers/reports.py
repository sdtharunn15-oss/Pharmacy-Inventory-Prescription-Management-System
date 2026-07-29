from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, role_required
from app.models import Medicine, Order, Prescription, User
from app.schemas import MedicineResponse, OrderResponse

router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)


@router.get(
    "/medicines/search",
    response_model=list[MedicineResponse]
)
def search_medicines(
    keyword: str = Query(...),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    medicines = (
        db.query(Medicine)
        .filter(
            or_(
                Medicine.medicine_name.ilike(f"%{keyword}%"),
                Medicine.batch_number.ilike(f"%{keyword}%")
            )
        )
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return medicines


@router.get(
    "/medicines/low-stock",
    response_model=list[MedicineResponse]
)
def low_stock(
    threshold: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required("Admin", "Pharmacist"))
):

    return (
        db.query(Medicine)
        .filter(Medicine.stock_quantity <= threshold)
        .all()
    )


@router.get(
    "/medicines/nearing-expiry",
    response_model=list[MedicineResponse]
)
def nearing_expiry(
    days: int = Query(30, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required("Admin", "Pharmacist"))
):

    expiry_limit = date.today() + timedelta(days=days)

    return (
        db.query(Medicine)
        .filter(Medicine.expiry_date <= expiry_limit)
        .all()
    )


@router.get(
    "/customer/orders",
    response_model=list[OrderResponse]
)
def customer_order_history(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    query = (
        db.query(Order)
        .join(Prescription)
    )

    if current_user.role == "Customer":
        query = query.filter(
            Prescription.customer_id == current_user.id
        )

    return (
        query.offset((page - 1) * limit)
        .limit(limit)
        .all()
    )