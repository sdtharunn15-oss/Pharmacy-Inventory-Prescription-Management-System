from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# =========================
# Authentication Schemas
# =========================

class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    id: Optional[int] = None


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str

    model_config = ConfigDict(from_attributes=True)


# =========================
# Medicine Schemas
# =========================

class MedicineBase(BaseModel):
    medicine_name: str
    batch_number: str
    manufacturer: str
    expiry_date: date
    unit_price: float = Field(..., gt=0)
    stock_quantity: int = Field(..., ge=0)


class MedicineCreate(MedicineBase):
    pass


class MedicineUpdate(BaseModel):
    medicine_name: Optional[str] = None
    manufacturer: Optional[str] = None
    expiry_date: Optional[date] = None
    unit_price: Optional[float] = Field(None, gt=0)
    stock_quantity: Optional[int] = Field(None, ge=0)


class MedicineResponse(MedicineBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# =========================
# Prescription Schemas
# =========================

class PrescriptionBase(BaseModel):
    customer_id: int
    doctor_name: str
    prescription_date: date
    status: str = "Pending"


class PrescriptionCreate(PrescriptionBase):
    pass


class PrescriptionUpdate(BaseModel):
    doctor_name: Optional[str] = None
    prescription_date: Optional[date] = None
    status: Optional[str] = None


class PrescriptionResponse(PrescriptionBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# =========================
# Order Schemas
# =========================

class OrderCreate(BaseModel):
    prescription_id: int
    medicine_id: int
    quantity: int = Field(..., gt=0)


class OrderResponse(BaseModel):
    id: int
    prescription_id: int
    medicine_id: int
    quantity: int
    total_amount: float
    payment_status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =========================
# Generic Message Schema
# =========================

class Message(BaseModel):
    message: str