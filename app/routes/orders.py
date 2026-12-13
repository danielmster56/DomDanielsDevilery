from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.crud import (
    get_order, get_orders, get_orders_count,
    create_order, update_order, update_order_status, delete_order
)
from app.schemas import (
    OrderCreate, OrderUpdate, OrderStatusUpdate, OrderResponse,
    PaginatedResponse
)
from app.models import OrderStatus

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get("", response_model=PaginatedResponse)
def list_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[OrderStatus] = None,
    customer_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """List all orders with pagination and filters"""
    skip = (page - 1) * page_size
    orders = get_orders(db, skip=skip, limit=page_size, status=status, customer_id=customer_id)
    total = get_orders_count(db, status=status, customer_id=customer_id)

    items = [OrderResponse.model_validate(o, from_attributes=True) for o in orders]
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.get("/{order_id}", response_model=OrderResponse)
def get_order_by_id(order_id: int, db: Session = Depends(get_db)):
    """Get a single order by ID"""
    order = get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return OrderResponse.model_validate(order, from_attributes=True)


@router.post("", response_model=OrderResponse, status_code=201)
def create_new_order(order: OrderCreate, db: Session = Depends(get_db)):
    """Create a new order"""
    try:
        db_order = create_order(db, order)
        return OrderResponse.model_validate(db_order, from_attributes=True)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{order_id}", response_model=OrderResponse)
def update_existing_order(order_id: int, order: OrderUpdate, db: Session = Depends(get_db)):
    """Update an existing order"""
    db_order = update_order(db, order_id, order)
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    return OrderResponse.model_validate(db_order, from_attributes=True)


@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status_endpoint(order_id: int, status_update: OrderStatusUpdate, db: Session = Depends(get_db)):
    """Update order status"""
    db_order = update_order_status(db, order_id, status_update.status)
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    return OrderResponse.model_validate(db_order, from_attributes=True)


@router.delete("/{order_id}", status_code=204)
def delete_existing_order(order_id: int, db: Session = Depends(get_db)):
    """Delete an order"""
    success = delete_order(db, order_id)
    if not success:
        raise HTTPException(status_code=404, detail="Order not found")
    return None