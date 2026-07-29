from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, nullable=False, unique=True)
    email = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)
    role = Column(String, nullable=False)

    prescriptions = relationship("Prescription", back_populates="customer")


class Medicine(Base):
    __tablename__ = "medicines"

    id = Column(Integer, primary_key=True, index=True)
    medicine_name = Column(String, nullable=False, index=True)
    batch_number = Column(String, nullable=False, unique=True, index=True)
    manufacturer = Column(String, nullable=False)
    expiry_date = Column(Date, nullable=False)
    unit_price = Column(Float, nullable=False)
    stock_quantity = Column(Integer, nullable=False)

    orders = relationship("Order", back_populates="medicine")


class Prescription(Base):
    __tablename__ = "prescriptions"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    doctor_name = Column(String, nullable=False)
    prescription_date = Column(Date, nullable=False)
    status = Column(String, default="Pending")

    customer = relationship("User", back_populates="prescriptions")
    orders = relationship("Order", back_populates="prescription")


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    prescription_id = Column(
        Integer,
        ForeignKey("prescriptions.id"),
        nullable=False
    )

    medicine_id = Column(
        Integer,
        ForeignKey("medicines.id"),
        nullable=False
    )

    quantity = Column(Integer, nullable=False)
    total_amount = Column(Float, nullable=False)
    payment_status = Column(String, default="Pending")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    prescription = relationship(
        "Prescription",
        back_populates="orders"
    )

    medicine = relationship(
        "Medicine",
        back_populates="orders"
    )