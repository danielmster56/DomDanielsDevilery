# Pizza Delivery API

A RESTful API for a pizza delivery service built with **FastAPI**, **SQLAlchemy**, and **SQLite**.

## Features

- **Menu Management**: Categories, products, and toppings
- **Customer Management**: Customer profiles with addresses
- **Order Processing**: Full order lifecycle (pending → confirmed → preparing → ready → out for delivery → delivered)
- **Cart Calculation**: Real-time price calculation with size, crust, and topping options
- **Flexible Pricing**: Size multipliers, crust extras, and topping pricing
- **Delivery Logic**: Free delivery over threshold, configurable fees
- **Tax Calculation**: Configurable tax rate
- **Pagination**: All list endpoints support pagination
- **Filtering & Search**: Filter products by category, availability, and search terms
- **Auto-generated Docs**: Swagger UI at `/docs` and ReDoc at `/redoc`

## Tech Stack

- **Framework**: FastAPI 0.109+
- **Database**: SQLite (development) / PostgreSQL (production ready)
- **ORM**: SQLAlchemy 2.0
- **Validation**: Pydantic 2.5+
- **Server**: Uvicorn

## Project Structure

```
pizza-delivery/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── crud.py              # Database operations
│   └── routes/
│       ├── __init__.py
│       ├── health.py        # Health check
│       ├── categories.py    # Category endpoints
│       ├── toppings.py      # Topping endpoints
│       ├── products.py      # Product endpoints
│       ├── customers.py     # Customer endpoints
│       ├── orders.py        # Order endpoints
│       └── cart.py          # Cart calculation endpoints
├── seed.py                  # Database seeding script
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variables template
└── README.md
```

## Quick Start

### 1. Create Virtual Environment

```bash
cd pizza-delivery
python -m venv venv
```

### 2. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env if needed (defaults work for SQLite)
```

### 5. Initialize & Seed Database

```bash
python seed.py
```

### 6. Run Development Server

```bash
uvicorn app.main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Health
- `GET /health` - Health check

### Categories
- `GET /categories` - List categories (paginated)
- `GET /categories/{id}` - Get category
- `POST /categories` - Create category
- `PUT /categories/{id}` - Update category
- `DELETE /categories/{id}` - Delete category

### Toppings
- `GET /toppings` - List toppings (paginated)
- `GET /toppings/{id}` - Get topping
- `POST /toppings` - Create topping
- `PUT /toppings/{id}` - Update topping
- `DELETE /toppings/{id}` - Delete topping

### Products
- `GET /products` - List products (paginated, filterable)
  - Query params: `category_id`, `available_only`, `search`
- `GET /products/{id}` - Get product with toppings
- `POST /products` - Create product
- `PUT /products/{id}` - Update product
- `DELETE /products/{id}` - Delete product

### Customers
- `GET /customers` - List customers (paginated)
- `GET /customers/{id}` - Get customer
- `GET /customers/email/{email}` - Get customer by email
- `POST /customers` - Create customer
- `PUT /customers/{id}` - Update customer
- `DELETE /customers/{id}` - Delete customer

### Orders
- `GET /orders` - List orders (paginated, filterable)
  - Query params: `status`, `customer_id`
- `GET /orders/{id}` - Get order with items
- `POST /orders` - Create order
- `PUT /orders/{id}` - Update order
- `PATCH /orders/{id}/status` - Update order status
- `DELETE /orders/{id}` - Delete order

### Cart
- `POST /cart/calculate` - Calculate cart totals
- `POST /cart/validate` - Validate cart items

## Order Flow

1. **Customer browses products** → `GET /products`
2. **Customer adds to cart** → Frontend manages cart state
3. **Calculate totals** → `POST /cart/calculate` with cart items
4. **Create customer** (if new) → `POST /customers`
5. **Place order** → `POST /orders` with customer_id and items
6. **Kitchen updates status** → `PATCH /orders/{id}/status`
7. **Track order** → `GET /orders/{id}`

## Pricing Logic

| Size | Multiplier |
|------|------------|
| Small | 0.8x |
| Medium | 1.0x (base) |
| Large | 1.3x |
| Extra Large | 1.6x |

| Crust | Extra |
|-------|-------|
| Thin | $0.00 |
| Regular | $0.00 |
| Thick | $1.00 |
| Stuffed | $2.00 |

**Delivery**: $5.00 (free over $50.00)
**Tax**: 10%

## Example: Create Order

```bash
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "delivery_address": "123 Main St, City",
    "payment_method": "cash",
    "items": [
      {
        "product_id": 1,
        "quantity": 1,
        "size": "large",
        "crust_type": "regular",
        "selected_toppings": [2, 3]
      }
    ]
  }'
```

## Example: Calculate Cart

```bash
curl -X POST http://localhost:8000/cart/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "items": [
      {
        "product_id": 1,
        "quantity": 2,
        "size": "medium",
        "crust_type": "thin",
        "selected_toppings": [2]
      }
    ]
  }'
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./pizza_delivery.db` | Database connection string |
| `APP_ENV` | `development` | Application environment |
| `DEBUG` | `True` | Debug mode |
| `CORS_ORIGINS` | `*` | Allowed CORS origins |

## Production Deployment

1. **Use PostgreSQL**: Update `DATABASE_URL` in `.env`
2. **Set `APP_ENV=production` and `DEBUG=False`**
3. **Configure specific CORS origins**
4. **Run with Gunicorn + Uvicorn workers**:
   ```bash
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```
5. **Use a reverse proxy** (Nginx) with SSL

## Testing

Run the API and test with the interactive Swagger UI at `/docs`, or use any HTTP client (Postman, Insomnia, curl).

## License

MIT License