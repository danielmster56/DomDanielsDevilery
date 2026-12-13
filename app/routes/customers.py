from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.crud import (
    get_customer, get_customer_by_email, get_customers,
    create_customer, update_customer, delete_customer
)
from app.schemas import (
    CustomerCreate, CustomerUpdate, CustomerResponse,
    PaginatedResponse
)

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("", response_model=PaginatedResponse)
def list_customers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List all customers with pagination"""
    skip = (page - 1) * page_size
    customers = get_customers(db, skip=skip, limit=page_size)
    total = len(get_customers(db))

    items = [CustomerResponse.model_validate(c, from_attributes=True) for c in customers]
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer_by_id(customer_id: int, db: Session = Depends(get_db)):
    """Get a single customer by ID"""
    customer = get_customer(db, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return CustomerResponse.model_validate(customer, from_attributes=True)


@router.get("/email/{email}", response_model=CustomerResponse)
def get_customer_by_email_endpoint(email: str, db: Session = Depends(get_db)):
    """Get a customer by email"""
    customer = get_customer_by_email(db, email)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return CustomerResponse.model_validate(customer, from_attributes=True)


@router.post("", response_model=CustomerResponse, status_code=201)
def create_new_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
    """Create a new customer"""
    existing = get_customer_by_email(db, customer.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    db_customer = create_customer(db, customer)
    return CustomerResponse.model_validate(db_customer, from_attributes=True)


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_existing_customer(customer_id: int, customer: CustomerUpdate, db: Session = Depends(get_db)):
    """Update an existing customer"""
    db_customer = update_customer(db, customer_id, customer)
    if not db_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return CustomerResponse.model_validate(db_customer, from_attributes=True)


@router.delete("/{customer_id}", status_code=204)
def delete_existing_customer(customer_id: int, db: Session = Depends(get_db)):
    """Delete a customer"""
    success = delete_customer(db, customer_id)
    if not success:
        raise HTTPException(status_code=404, detail="Customer not found")
    return None