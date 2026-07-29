from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, role_required
from app.models import Prescription, User
from app.schemas import (
    PrescriptionCreate,
    PrescriptionUpdate,
    PrescriptionResponse,
)

router = APIRouter(
    prefix="/prescriptions",
    tags=["Prescriptions"]
)


@router.post(
    "",
    response_model=PrescriptionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_prescription(
    prescription: PrescriptionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required("Admin", "Pharmacist"))
):
    customer = db.query(User).filter(
        User.id == prescription.customer_id,
        User.role == "Customer"
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found."
        )

    new_prescription = Prescription(**prescription.model_dump())

    db.add(new_prescription)
    db.commit()
    db.refresh(new_prescription)

    return new_prescription


@router.get(
    "",
    response_model=list[PrescriptionResponse]
)
def get_prescriptions(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Prescription)

    if current_user.role == "Customer":
        query = query.filter(
            Prescription.customer_id == current_user.id
        )

    return (
        query.offset((page - 1) * limit)
        .limit(limit)
        .all()
    )


@router.get(
    "/{prescription_id}",
    response_model=PrescriptionResponse
)
def get_prescription(
    prescription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    prescription = db.query(Prescription).filter(
        Prescription.id == prescription_id
    ).first()

    if not prescription:
        raise HTTPException(
            status_code=404,
            detail="Prescription not found."
        )

    if (
        current_user.role == "Customer"
        and prescription.customer_id != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="Permission denied."
        )

    return prescription


@router.put(
    "/{prescription_id}",
    response_model=PrescriptionResponse
)
def update_prescription(
    prescription_id: int,
    prescription: PrescriptionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required("Admin", "Pharmacist"))
):
    db_prescription = db.query(Prescription).filter(
        Prescription.id == prescription_id
    ).first()

    if not db_prescription:
        raise HTTPException(
            status_code=404,
            detail="Prescription not found."
        )

    update_data = prescription.model_dump(exclude_unset=True)

    allowed_status = [
        "Pending",
        "Verified",
        "Dispensed"
    ]

    if (
        "status" in update_data
        and update_data["status"] not in allowed_status
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid prescription status."
        )

    for key, value in update_data.items():
        setattr(db_prescription, key, value)

    db.commit()
    db.refresh(db_prescription)

    return db_prescription