from fastapi import FastAPI, Depends, HTTPException, Query
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db, init_db
from models.customer import Customer
from services.ingestion import ingest_pipeline

app = FastAPI(title="Customer Pipeline Service", version="1.0.0")


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/api/health")
def health():
    return {"status": "healthy", "service": "pipeline-service"}


@app.post("/api/ingest", responses={500: {"description": "Ingestion failed"}})
def ingest(db: Annotated[Session, Depends(get_db)]):
    """Fetch all data from Flask and upsert into PostgreSQL."""
    try:
        count = ingest_pipeline()
        return {"status": "success", "records_processed": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")


@app.get("/api/customers")
def list_customers(
    db: Annotated[Session, Depends(get_db)],
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
):
    """Return paginated customers from the database."""
    total = db.query(func.count(Customer.customer_id)).scalar()
    offset = (page - 1) * limit
    customers = db.query(Customer).offset(offset).limit(limit).all()

    return {
        "data": [customer_to_dict(c) for c in customers],
        "total": total,
        "page": page,
        "limit": limit,
    }


@app.get("/api/customers/{customer_id}", responses={404: {"description": "Customer not found"}})
def get_customer(customer_id: str, db: Annotated[Session, Depends(get_db)]):
    """Return a single customer or 404."""
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer '{customer_id}' not found")
    return {"data": customer_to_dict(customer)}


def customer_to_dict(c: Customer) -> dict:
    return {
        "customer_id": c.customer_id,
        "first_name": c.first_name,
        "last_name": c.last_name,
        "email": c.email,
        "phone": c.phone,
        "address": c.address,
        "date_of_birth": c.date_of_birth.isoformat() if c.date_of_birth else None,
        "account_balance": float(c.account_balance) if c.account_balance is not None else None,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    }
