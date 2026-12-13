from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.crud import (
    get_product, get_products, get_products_count,
    create_product, update_product, delete_product
)
from app.schemas import (
    ProductCreate, ProductUpdate, ProductResponse,
    PaginatedResponse
)

router = APIRouter(prefix="/products", tags=["Products"])


def _product_to_response(product) -> ProductResponse:
    """Convert SQLAlchemy Product to ProductResponse with all relationships"""
    return ProductResponse(
        id=product.id,
        name=product.name,
        description=product.description,
        base_price=product.base_price,
        image_url=product.image_url,
        category_id=product.category_id,
        is_available=product.is_available,
        created_at=product.created_at,
        updated_at=product.updated_at,
        category=product.category,
        toppings=product.toppings
    )


@router.get("", response_model=PaginatedResponse)
def list_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category_id: Optional[int] = None,
    available_only: bool = True,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all products with pagination and filters"""
    skip = (page - 1) * page_size
    products = get_products(
        db, skip=skip, limit=page_size,
        category_id=category_id, available_only=available_only, search=search
    )
    total = get_products_count(
        db, category_id=category_id, available_only=available_only, search=search
    )

    items = [_product_to_response(p) for p in products]
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.get("/{product_id}", response_model=ProductResponse)
def get_product_by_id(product_id: int, db: Session = Depends(get_db)):
    """Get a single product by ID"""
    product = get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return _product_to_response(product)


@router.post("", response_model=ProductResponse, status_code=201)
def create_new_product(product: ProductCreate, db: Session = Depends(get_db)):
    """Create a new product"""
    db_product = create_product(db, product)
    return _product_to_response(db_product)


@router.put("/{product_id}", response_model=ProductResponse)
def update_existing_product(product_id: int, product: ProductUpdate, db: Session = Depends(get_db)):
    """Update an existing product"""
    db_product = update_product(db, product_id, product)
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    return _product_to_response(db_product)


@router.delete("/{product_id}", status_code=204)
def delete_existing_product(product_id: int, db: Session = Depends(get_db)):
    """Delete a product"""
    success = delete_product(db, product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")
    return None