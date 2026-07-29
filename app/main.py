from fastapi import FastAPI

from app.database import Base, engine
from app.routers.auth import router as auth_router
from app.routers.medicines import router as medicine_router
from app.routers.prescriptions import router as prescription_router
from app.routers.orders import router as order_router
from app.routers.reports import router as reports_router
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Pharmacy Inventory & Prescription Management System")

app.include_router(auth_router)
app.include_router(medicine_router)
app.include_router(prescription_router)
app.include_router(order_router)
app.include_router(reports_router)

@app.get("/")
def root():
    return {"message": "Pharmacy Inventory & Prescription Management System API"}