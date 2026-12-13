from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from typing import List, Optional
from app.models import (
    Category, Product, Topping, ProductTopping,
    Customer, Order, OrderItem, OrderItemTopping,
    OrderStatus, PizzaSize, CrustType
)
from app.schemas import (
    CategoryCreate, CategoryUpdate,
    ToppingCreate, ToppingUpdate,
    ProductCreate, ProductUpdate,
    CustomerCreate, CustomerUpdate,
    OrderCreate, OrderUpdate, OrderStatusUpdate,
    OrderItemCreate, OrderItemUpdate,
    CartItemCreate
)


# Constants
TAX_RATE = 0.10  # 10% tax
DELIVERY_FEE = 5.00  # Fixed delivery fee
FREE_DELIVERY_THRESHOLD = 50.00  # Free delivery over $50


# Helper function for price calculations
def calculate_price(base_price: float, size: Optional[PizzaSize], crust: Optional[CrustType], toppings_extra: float) -> float:
    """Calculate final price based on size, crust, and toppings"""
    size_multiplier = {
        PizzaSize.SMALL: 0.8,
        PizzaSize.MEDIUM: 1.0,
        PizzaSize.LARGE: 1.3,
        PizzaSize.EXTRA_LARGE: 1.6,
    }
    crust_extra = {
        CrustType.THIN: 0.0,
        CrustType.REGULAR: 0.0,
        CrustType.THICK: 1.0,
        CrustType.STUFFED: 2.0,
    }
    multiplier = size_multiplier.get(size, 1.0) if size else 1.0
    crust_price = crust_extra.get(crust, 0.0) if crust else 0.0
    return round((base_price * multiplier) + crust_price + toppings_extra, 2)


# Category CRUD
def get_category(db: Session, category_id: int) -> Optional[Category]:
    return db.query(Category).filter(Category.id == category_id).first()


def get_categories(db: Session, skip: int = 0, limit: int = 100, active_only: bool = True) -> List[Category]:
    query = db.query(Category)
    if active_only:
        query = query.filter(Category.is_active == True)
    return query.offset(skip).limit(limit).all()


def get_categories_count(db: Session, active_only: bool = True) -> int:
    query = db.query(Category)
    if active_only:
        query = query.filter(Category.is_active == True)
    return query.count()


def create_category(db: Session, category: CategoryCreate) -> Category:
    db_category = Category(**category.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category


def update_category(db: Session, category_id: int, category: CategoryUpdate) -> Optional[Category]:
    db_category = get_category(db, category_id)
    if not db_category:
        return None
    update_data = category.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_category, field, value)
    db.commit()
    db.refresh(db_category)
    return db_category


def delete_category(db: Session, category_id: int) -> bool:
    db_category = get_category(db, category_id)
    if not db_category:
        return False
    db.delete(db_category)
    db.commit()
    return True


# Topping CRUD
def get_topping(db: Session, topping_id: int) -> Optional[Topping]:
    return db.query(Topping).filter(Topping.id == topping_id).first()


def get_toppings(db: Session, skip: int = 0, limit: int = 100, active_only: bool = True) -> List[Topping]:
    query = db.query(Topping)
    if active_only:
        query = query.filter(Topping.is_active == True)
    return query.offset(skip).limit(limit).all()


def create_topping(db: Session, topping: ToppingCreate) -> Topping:
    db_topping = Topping(**topping.model_dump())
    db.add(db_topping)
    db.commit()
    db.refresh(db_topping)
    return db_topping


def update_topping(db: Session, topping_id: int, topping: ToppingUpdate) -> Optional[Topping]:
    db_topping = get_topping(db, topping_id)
    if not db_topping:
        return None
    update_data = topping.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_topping, field, value)
    db.commit()
    db.refresh(db_topping)
    return db_topping


def delete_topping(db: Session, topping_id: int) -> bool:
    db_topping = get_topping(db, topping_id)
    if not db_topping:
        return False
    db.delete(db_topping)
    db.commit()
    return True


# Product CRUD
def get_product(db: Session, product_id: int) -> Optional[Product]:
    return db.query(Product).options(
        joinedload(Product.category),
        joinedload(Product.toppings).joinedload(ProductTopping.topping)
    ).filter(Product.id == product_id).first()


def get_products(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    category_id: Optional[int] = None,
    available_only: bool = True,
    search: Optional[str] = None
) -> List[Product]:
    query = db.query(Product).options(
        joinedload(Product.category),
        joinedload(Product.toppings).joinedload(ProductTopping.topping)
    )
    if available_only:
        query = query.filter(Product.is_available == True)
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))
    return query.offset(skip).limit(limit).all()


def get_products_count(
    db: Session,
    category_id: Optional[int] = None,
    available_only: bool = True,
    search: Optional[str] = None
) -> int:
    query = db.query(Product)
    if available_only:
        query = query.filter(Product.is_available == True)
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))
    return query.count()


def create_product(db: Session, product: ProductCreate) -> Product:
    toppings_data = product.toppings
    product_data = product.model_dump(exclude={"toppings"})
    db_product = Product(**product_data)
    db.add(db_product)
    db.flush()  # Get ID without committing

    for topping_data in toppings_data:
        db_product_topping = ProductTopping(
            product_id=db_product.id,
            **topping_data.model_dump()
        )
        db.add(db_product_topping)

    db.commit()
    db.refresh(db_product)
    return get_product(db, db_product.id)


def update_product(db: Session, product_id: int, product: ProductUpdate) -> Optional[Product]:
    db_product = get_product(db, product_id)
    if not db_product:
        return None

    update_data = product.model_dump(exclude_unset=True, exclude={"toppings"})
    for field, value in update_data.items():
        setattr(db_product, field, value)

    if product.toppings is not None:
        # Remove existing toppings
        db.query(ProductTopping).filter(ProductTopping.product_id == product_id).delete()
        # Add new toppings
        for topping_data in product.toppings:
            db_product_topping = ProductTopping(
                product_id=product_id,
                **topping_data.model_dump()
            )
            db.add(db_product_topping)

    db.commit()
    db.refresh(db_product)
    return get_product(db, product_id)


def delete_product(db: Session, product_id: int) -> bool:
    db_product = get_product(db, product_id)
    if not db_product:
        return False
    db.delete(db_product)
    db.commit()
    return True


# Customer CRUD
def get_customer(db: Session, customer_id: int) -> Optional[Customer]:
    return db.query(Customer).filter(Customer.id == customer_id).first()


def get_customer_by_email(db: Session, email: str) -> Optional[Customer]:
    return db.query(Customer).filter(Customer.email == email).first()


def get_customers(db: Session, skip: int = 0, limit: int = 100) -> List[Customer]:
    return db.query(Customer).offset(skip).limit(limit).all()


def create_customer(db: Session, customer: CustomerCreate) -> Customer:
    db_customer = Customer(**customer.model_dump())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer


def update_customer(db: Session, customer_id: int, customer: CustomerUpdate) -> Optional[Customer]:
    db_customer = get_customer(db, customer_id)
    if not db_customer:
        return None
    update_data = customer.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_customer, field, value)
    db.commit()
    db.refresh(db_customer)
    return db_customer


def delete_customer(db: Session, customer_id: int) -> bool:
    db_customer = get_customer(db, customer_id)
    if not db_customer:
        return False
    db.delete(db_customer)
    db.commit()
    return True


# Order CRUD
def get_order(db: Session, order_id: int) -> Optional[Order]:
    return db.query(Order).options(
        joinedload(Order.customer),
        joinedload(Order.items).joinedload(OrderItem.product),
        joinedload(Order.items).joinedload(OrderItem.selected_toppings).joinedload(OrderItemTopping.topping)
    ).filter(Order.id == order_id).first()


def get_orders(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    status: Optional[OrderStatus] = None,
    customer_id: Optional[int] = None
) -> List[Order]:
    query = db.query(Order).options(
        joinedload(Order.customer),
        joinedload(Order.items).joinedload(OrderItem.product),
        joinedload(Order.items).joinedload(OrderItem.selected_toppings).joinedload(OrderItemTopping.topping)
    )
    if status:
        query = query.filter(Order.status == status)
    if customer_id:
        query = query.filter(Order.customer_id == customer_id)
    return query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()


def get_orders_count(
    db: Session,
    status: Optional[OrderStatus] = None,
    customer_id: Optional[int] = None
) -> int:
    query = db.query(Order)
    if status:
        query = query.filter(Order.status == status)
    if customer_id:
        query = query.filter(Order.customer_id == customer_id)
    return query.count()


def create_order(db: Session, order: OrderCreate) -> Order:
    # Calculate prices
    subtotal = 0.0
    order_items = []

    for item_data in order.items:
        product = get_product(db, item_data.product_id)
        if not product or not product.is_available:
            raise ValueError(f"Product {item_data.product_id} not found or unavailable")

        # Calculate topping extra price
        toppings_extra = 0.0
        selected_toppings = []
        # item_data.selected_toppings is a list of OrderItemToppingCreate objects
        for topping_item in item_data.selected_toppings:
            topping_id = topping_item.topping_id
            extra_price = topping_item.extra_price
            
            if topping_id:
                topping = get_topping(db, topping_id)
                if topping and topping.is_active:
                    # Check if it's a default topping for this product
                    product_topping = db.query(ProductTopping).filter(
                        ProductTopping.product_id == product.id,
                        ProductTopping.topping_id == topping.id
                    ).first()
                    extra = extra_price if extra_price else (product_topping.extra_price if product_topping and not product_topping.is_default else topping.price)
                    toppings_extra += extra
                    selected_toppings.append({
                        "topping_id": topping.id,
                        "extra_price": extra
                    })

        unit_price = calculate_price(
            product.base_price,
            item_data.size,
            item_data.crust_type,
            toppings_extra
        )
        total_price = unit_price * item_data.quantity
        subtotal += total_price

        order_items.append({
            "product_id": product.id,
            "quantity": item_data.quantity,
            "size": item_data.size,
            "crust_type": item_data.crust_type,
            "unit_price": unit_price,
            "total_price": total_price,
            "special_instructions": item_data.special_instructions,
            "selected_toppings": selected_toppings
        })

    # Calculate totals
    delivery_fee = 0.0 if subtotal >= FREE_DELIVERY_THRESHOLD else DELIVERY_FEE
    tax = round(subtotal * TAX_RATE, 2)
    total = round(subtotal + delivery_fee + tax, 2)

    # Create order
    db_order = Order(
        customer_id=order.customer_id,
        subtotal=subtotal,
        delivery_fee=delivery_fee,
        tax=tax,
        total=total,
        payment_method=order.payment_method,
        delivery_address=order.delivery_address,
        delivery_notes=order.delivery_notes,
        status=OrderStatus.PENDING,
        payment_status="pending"
    )
    db.add(db_order)
    db.flush()

    # Create order items
    for item_data in order_items:
        selected_toppings = item_data.pop("selected_toppings")
        db_item = OrderItem(order_id=db_order.id, **item_data)
        db.add(db_item)
        db.flush()

        for topping_data in selected_toppings:
            db_topping = OrderItemTopping(order_item_id=db_item.id, **topping_data)
            db.add(db_topping)

    db.commit()
    db.refresh(db_order)
    return get_order(db, db_order.id)


def update_order(db: Session, order_id: int, order: OrderUpdate) -> Optional[Order]:
    db_order = get_order(db, order_id)
    if not db_order:
        return None
    update_data = order.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_order, field, value)
    db.commit()
    db.refresh(db_order)
    return get_order(db, order_id)


def update_order_status(db: Session, order_id: int, status: OrderStatus) -> Optional[Order]:
    db_order = get_order(db, order_id)
    if not db_order:
        return None
    db_order.status = status
    db.commit()
    db.refresh(db_order)
    return get_order(db, order_id)


def delete_order(db: Session, order_id: int) -> bool:
    db_order = get_order(db, order_id)
    if not db_order:
        return False
    db.delete(db_order)
    db.commit()
    return True


# Cart calculation helper
def calculate_cart_totals(db: Session, cart_items: List[CartItemCreate]) -> dict:
    """Calculate cart totals from cart items"""
    subtotal = 0.0
    calculated_items = []

    for item in cart_items:
        product = get_product(db, item.product_id)
        if not product or not product.is_available:
            continue

        # Calculate topping extra price
        toppings_extra = 0.0
        for topping_id in item.selected_toppings:
            topping = get_topping(db, topping_id)
            if topping and topping.is_active:
                product_topping = db.query(ProductTopping).filter(
                    ProductTopping.product_id == product.id,
                    ProductTopping.topping_id == topping.id
                ).first()
                extra = product_topping.extra_price if product_topping and not product_topping.is_default else topping.price
                toppings_extra += extra

        unit_price = calculate_price(
            product.base_price,
            item.size,
            item.crust_type,
            toppings_extra
        )
        total_price = unit_price * item.quantity
        subtotal += total_price

        calculated_items.append({
            "product": product,
            "quantity": item.quantity,
            "size": item.size,
            "crust_type": item.crust_type,
            "special_instructions": item.special_instructions,
            "selected_toppings": item.selected_toppings,
            "unit_price": unit_price,
            "total_price": total_price
        })

    delivery_fee = 0.0 if subtotal >= FREE_DELIVERY_THRESHOLD else DELIVERY_FEE
    tax = round(subtotal * TAX_RATE, 2)
    total = round(subtotal + delivery_fee + tax, 2)

    return {
        "items": calculated_items,
        "subtotal": round(subtotal, 2),
        "delivery_fee": delivery_fee,
        "tax": tax,
        "total": total
    }