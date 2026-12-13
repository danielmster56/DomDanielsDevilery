from pydantic import BaseModel, EmailStr, Field, validator
from typing import List, Any, Optional
from datetime import datetime
from app.models import OrderStatus, PizzaSize, CrustType


# Category Schemas
class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    image_url: Optional[str] = None


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    image_url: Optional[str] = None
    is_active: Optional[bool] = None


class CategoryResponse(CategoryBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Topping Schemas
class ToppingBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(default=0.0, ge=0)
    is_vegetarian: bool = True
    is_vegan: bool = False
    is_spicy: bool = False
    image_url: Optional[str] = None


class ToppingCreate(ToppingBase):
    pass


class ToppingUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    price: Optional[float] = Field(None, ge=0)
    is_vegetarian: Optional[bool] = None
    is_vegan: Optional[bool] = None
    is_spicy: Optional[bool] = None
    image_url: Optional[str] = None
    is_active: Optional[bool] = None


class ToppingResponse(ToppingBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True


# Product Schemas
class ProductToppingBase(BaseModel):
    topping_id: int
    is_default: bool = False
    extra_price: float = Field(default=0.0, ge=0)


class ProductToppingCreate(ProductToppingBase):
    pass


class ProductToppingResponse(ProductToppingBase):
    id: int
    topping: ToppingResponse

    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    base_price: float = Field(..., ge=0)
    image_url: Optional[str] = None
    category_id: int


class ProductCreate(ProductBase):
    toppings: List[ProductToppingCreate] = Field(default_factory=list)


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    base_price: Optional[float] = Field(None, ge=0)
    image_url: Optional[str] = None
    category_id: Optional[int] = None
    is_available: Optional[bool] = None
    toppings: Optional[List[ProductToppingCreate]] = None


class ProductResponse(ProductBase):
    id: int
    is_available: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    category: CategoryResponse
    toppings: List[ProductToppingResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True


# Customer Schemas
class CustomerBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    email: EmailStr
    phone: str = Field(..., min_length=10, max_length=20)
    address: str = Field(..., min_length=1)
    city: str = Field(..., min_length=1, max_length=100)
    zip_code: str = Field(..., min_length=1, max_length=20)
    notes: Optional[str] = None


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, min_length=10, max_length=20)
    address: Optional[str] = None
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    zip_code: Optional[str] = Field(None, min_length=1, max_length=20)
    notes: Optional[str] = None


class CustomerResponse(CustomerBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Order Item Schemas
class OrderItemToppingBase(BaseModel):
    topping_id: int
    extra_price: float = Field(default=0.0, ge=0)


class OrderItemToppingCreate(OrderItemToppingBase):
    pass


class OrderItemToppingResponse(OrderItemToppingBase):
    id: int
    topping: ToppingResponse

    class Config:
        from_attributes = True


class OrderItemBase(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1)
    size: Optional[PizzaSize] = None
    crust_type: Optional[CrustType] = None
    special_instructions: Optional[str] = None
    selected_toppings: List[OrderItemToppingCreate] = Field(default_factory=list)


class OrderItemCreate(OrderItemBase):
    pass


class OrderItemUpdate(BaseModel):
    quantity: Optional[int] = Field(None, ge=1)
    size: Optional[PizzaSize] = None
    crust_type: Optional[CrustType] = None
    special_instructions: Optional[str] = None
    selected_toppings: Optional[List[OrderItemToppingCreate]] = None


class OrderItemResponse(OrderItemBase):
    id: int
    unit_price: float
    total_price: float
    created_at: datetime
    product: ProductResponse
    selected_toppings: List[OrderItemToppingResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True


# Order Schemas
class OrderBase(BaseModel):
    customer_id: int
    delivery_address: Optional[str] = None
    delivery_notes: Optional[str] = None
    payment_method: Optional[str] = Field(None, pattern="^(cash|card|pix)$")
    items: List[OrderItemCreate]


class OrderCreate(OrderBase):
    pass


class OrderUpdate(BaseModel):
    status: Optional[OrderStatus] = None
    payment_status: Optional[str] = Field(None, pattern="^(pending|paid|failed)$")
    delivery_address: Optional[str] = None
    delivery_notes: Optional[str] = None
    estimated_delivery_time: Optional[datetime] = None


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class OrderResponse(BaseModel):
    id: int
    customer_id: int
    status: OrderStatus
    subtotal: float
    delivery_fee: float
    tax: float
    total: float
    payment_method: Optional[str] = None
    payment_status: str
    delivery_address: Optional[str] = None
    delivery_notes: Optional[str] = None
    estimated_delivery_time: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    customer: CustomerResponse
    items: List[OrderItemResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True


# Cart Schemas (for frontend)
class CartItemBase(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1)
    size: Optional[PizzaSize] = None
    crust_type: Optional[CrustType] = None
    special_instructions: Optional[str] = None
    selected_toppings: List[int] = Field(default_factory=list)


class CartItemCreate(CartItemBase):
    pass


class CartItemResponse(CartItemBase):
    product: ProductResponse
    unit_price: float
    total_price: float

    class Config:
        from_attributes = True


class CartResponse(BaseModel):
    items: List[CartItemResponse] = Field(default_factory=list)
    subtotal: float = 0.0
    delivery_fee: float = 0.0
    tax: float = 0.0
    total: float = 0.0


# Pagination
class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int


# Health Check
class HealthCheck(BaseModel):
    status: str = "healthy"
    timestamp: datetime