from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.crud import (
    get_category, get_categories, get_categories_count,
    create_category, update_category, delete_category
)
from app.schemas import (
    CategoryCreate, CategoryUpdate, CategoryResponse,
    PaginatedResponse
)

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=PaginatedResponse)
def list_categories(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """List all categories with pagination"""
    skip = (page - 1) * page_size
    categories = get_categories(db, skip=skip, limit=page_size, active_only=active_only)
    total = get_categories_count(db, active_only=active_only)

    items = [CategoryResponse.model_validate(c, from_attributes=True) for c in categories]
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category_by_id(category_id: int, db: Session = Depends(get_db)):
    """Get a single category by ID"""
    category = get_category(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return CategoryResponse.model_validate(category, from_attributes=True)


@router.post("", response_model=CategoryResponse, status_code=201)
def create_new_category(category: CategoryCreate, db: Session = Depends(get_db)):
    """Create a new category"""
    db_category = create_category(db, category)
    return CategoryResponse.model_validate(db_category, from_attributes=True)


@router.put("/{category_id}", response_model=CategoryResponse)
def update_existing_category(category_id: int, category: CategoryUpdate, db: Session = Depends(get_db)):
    """Update an existing category"""
    db_category = update_category(db, category_id, category)
    if not db_category:
        raise HTTPException(status_code=404, detail="Category not found")
    return CategoryResponse.model_validate(db_category, from_attributes=True)


@router.delete("/{category_id}", status_code=204)
def delete_existing_category(category_id: int, db: Session = Depends(get_db)):
    """Delete a category"""
    success = delete_category(db, category_id)
    if not success:
        raise HTTPException(status_code=404, detail="Category not found")
    return None