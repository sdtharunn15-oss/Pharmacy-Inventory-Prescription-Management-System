from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, role_required
from app.models import Medicine, Order, Prescription, User
from app.schemas import OrderCreate, OrderResponse

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required("Admin", "Pharmacist"))
):

    prescription = (
        db.query(Prescription)
        .filter(Prescription.id == order.prescription_id)
        .first()
    )

    if not prescription:
        raise HTTPException(
            status_code=404,
            detail="Prescription not found."
        )

    if prescription.status != "Verified":
        raise HTTPException(
            status_code=400,
            detail="Prescription must be verified before dispensing medicines."
        )

    medicine = (
        db.query(Medicine)
        .filter(Medicine.id == order.medicine_id)
        .first()
    )

    if not medicine:
        raise HTTPException(
            status_code=404,
            detail="Medicine not found."
        )

    if medicine.expiry_date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Expired medicines cannot be sold."
        )

    if medicine.stock_quantity < order.quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient stock."
        )

    total_amount = medicine.unit_price * order.quantity

    medicine.stock_quantity -= order.quantity

    new_order = Order(
        prescription_id=order.prescription_id,
        medicine_id=order.medicine_id,
        quantity=order.quantity,
        total_amount=total_amount,
        payment_status="Pending"
    )

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    return new_order


@router.get(
    "",
    response_model=list[OrderResponse]
)
def get_orders(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    query = db.query(Order)

    if current_user.role == "Customer":
        query = (
            query.join(Prescription)
            .filter(Prescription.customer_id == current_user.id)
        )

    return (
        query.offset((page - 1) * limit)
        .limit(limit)
        .all()
    )


@router.get(
    "/{order_id}",
    response_model=OrderResponse
)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    order = (
        db.query(Order)
        .filter(Order.id == order_id)
        .first()
    )

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found."
        )

    if current_user.role == "Customer":

        prescription = (
            db.query(Prescription)
            .filter(Prescription.id == order.prescription_id)
            .first()
        )

        if prescription.customer_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="Permission denied."
            )

    return order