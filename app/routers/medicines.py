from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import role_required
from app.models import Medicine
from app.schemas import (
    MedicineCreate,
    MedicineUpdate,
    MedicineResponse,
    Message,
)

router = APIRouter(
    prefix="/medicines",
    tags=["Medicines"]
)


@router.post(
    "",
    response_model=MedicineResponse,
    status_code=status.HTTP_201_CREATED
)
def create_medicine(
    medicine: MedicineCreate,
    db: Session = Depends(get_db),
    current_user=Depends(role_required("Admin", "Pharmacist"))
):
    existing = (
        db.query(Medicine)
        .filter(Medicine.batch_number == medicine.batch_number)
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Batch number already exists."
        )

    new_medicine = Medicine(**medicine.model_dump())

    db.add(new_medicine)
    db.commit()
    db.refresh(new_medicine)

    return new_medicine


@router.get(
    "",
    response_model=list[MedicineResponse]
)
def get_medicines(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    search: str | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(role_required("Admin", "Pharmacist", "Customer"))
):
    query = db.query(Medicine)

    if search:
        query = query.filter(
            or_(
                Medicine.medicine_name.ilike(f"%{search}%"),
                Medicine.batch_number.ilike(f"%{search}%")
            )
        )

    medicines = (
        query.offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return medicines


@router.get(
    "/{medicine_id}",
    response_model=MedicineResponse
)
def get_medicine(
    medicine_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required("Admin", "Pharmacist", "Customer"))
):
    medicine = (
        db.query(Medicine)
        .filter(Medicine.id == medicine_id)
        .first()
    )

    if not medicine:
        raise HTTPException(
            status_code=404,
            detail="Medicine not found."
        )

    return medicine


@router.put(
    "/{medicine_id}",
    response_model=MedicineResponse
)
def update_medicine(
    medicine_id: int,
    medicine: MedicineUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(role_required("Admin", "Pharmacist"))
):
    db_medicine = (
        db.query(Medicine)
        .filter(Medicine.id == medicine_id)
        .first()
    )

    if not db_medicine:
        raise HTTPException(
            status_code=404,
            detail="Medicine not found."
        )

    update_data = medicine.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_medicine, key, value)

    db.commit()
    db.refresh(db_medicine)

    return db_medicine


@router.delete(
    "/{medicine_id}",
    response_model=Message
)
def delete_medicine(
    medicine_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(role_required("Admin"))
):
    medicine = (
        db.query(Medicine)
        .filter(Medicine.id == medicine_id)
        .first()
    )

    if not medicine:
        raise HTTPException(
            status_code=404,
            detail="Medicine not found."
        )

    db.delete(medicine)
    db.commit()

    return {"message": "Medicine deleted successfully."}


@router.get(
    "/reports/low-stock",
    response_model=list[MedicineResponse]
)
def low_stock(
    threshold: int = 10,
    db: Session = Depends(get_db),
    current_user=Depends(role_required("Admin", "Pharmacist"))
):
    return (
        db.query(Medicine)
        .filter(Medicine.stock_quantity <= threshold)
        .all()
    )


@router.get(
    "/reports/nearing-expiry",
    response_model=list[MedicineResponse]
)
def nearing_expiry(
    days: int = 30,
    db: Session = Depends(get_db),
    current_user=Depends(role_required("Admin", "Pharmacist"))
):
    from datetime import timedelta

    limit_date = date.today() + timedelta(days=days)

    return (
        db.query(Medicine)
        .filter(Medicine.expiry_date <= limit_date)
        .all()
    )