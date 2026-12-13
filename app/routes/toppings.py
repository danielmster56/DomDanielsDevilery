from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.crud import (
    get_topping, get_toppings,
    create_topping, update_topping, delete_topping
)
from app.schemas import (
    ToppingCreate, ToppingUpdate, ToppingResponse,
    PaginatedResponse
)

router = APIRouter(prefix="/toppings", tags=["Toppings"])


@router.get("", response_model=PaginatedResponse)
def list_toppings(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """List all toppings with pagination"""
    skip = (page - 1) * page_size
    toppings = get_toppings(db, skip=skip, limit=page_size, active_only=active_only)
    total = len(get_toppings(db, active_only=active_only))

    items = [ToppingResponse.model_validate(t, from_attributes=True) for t in toppings]
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.get("/{topping_id}", response_model=ToppingResponse)
def get_topping_by_id(topping_id: int, db: Session = Depends(get_db)):
    """Get a single topping by ID"""
    topping = get_topping(db, topping_id)
    if not topping:
        raise HTTPException(status_code=404, detail="Topping not found")
    return ToppingResponse.model_validate(topping, from_attributes=True)


@router.post("", response_model=ToppingResponse, status_code=201)
def create_new_topping(topping: ToppingCreate, db: Session = Depends(get_db)):
    """Create a new topping"""
    db_topping = create_topping(db, topping)
    return ToppingResponse.model_validate(db_topping, from_attributes=True)


@router.put("/{topping_id}", response_model=ToppingResponse)
def update_existing_topping(topping_id: int, topping: ToppingUpdate, db: Session = Depends(get_db)):
    """Update an existing topping"""
    db_topping = update_topping(db, topping_id, topping)
    if not db_topping:
        raise HTTPException(status_code=404, detail="Topping not found")
    return ToppingResponse.model_validate(db_topping, from_attributes=True)


@router.delete("/{topping_id}", status_code=204)
def delete_existing_topping(topping_id: int, db: Session = Depends(get_db)):
    """Delete a topping"""
    success = delete_topping(db, topping_id)
    if not success:
        raise HTTPException(status_code=404, detail="Topping not found")
    return None