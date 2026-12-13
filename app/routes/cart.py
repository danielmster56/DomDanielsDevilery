from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.crud import calculate_cart_totals, get_product
from app.schemas import (
    CartItemCreate, CartResponse, CartItemResponse,
    ProductResponse
)

router = APIRouter(prefix="/cart", tags=["Cart"])


@router.post("/calculate", response_model=CartResponse)
def calculate_cart(cart_items: List[CartItemCreate], db: Session = Depends(get_db)):
    """Calculate cart totals from items"""
    if not cart_items:
        return CartResponse()

    result = calculate_cart_totals(db, cart_items)

    # Convert to response format
    response_items = []
    for item in result["items"]:
        response_items.append(CartItemResponse(
            product_id=item["product"].id,
            quantity=item["quantity"],
            size=item["size"],
            crust_type=item["crust_type"],
            special_instructions=item["special_instructions"],
            selected_toppings=item["selected_toppings"],
            product=ProductResponse.model_validate(item["product"]),
            unit_price=item["unit_price"],
            total_price=item["total_price"]
        ))

    return CartResponse(
        items=response_items,
        subtotal=result["subtotal"],
        delivery_fee=result["delivery_fee"],
        tax=result["tax"],
        total=result["total"]
    )


@router.post("/validate", response_model=dict)
def validate_cart(cart_items: List[CartItemCreate], db: Session = Depends(get_db)):
    """Validate cart items availability and return any issues"""
    issues = []
    valid_items = []

    for item in cart_items:
        product = get_product(db, item.product_id)
        if not product:
            issues.append(f"Product {item.product_id} not found")
            continue
        if not product.is_available:
            issues.append(f"Product '{product.name}' is not available")
            continue
        valid_items.append(item)

    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "valid_items_count": len(valid_items)
    }