# Techstore Backend

Backend API for the Techstore e-commerce application. Built with **FastAPI** and Python.

## Features

- Shopping cart management
- Checkout with discount code validation
- Discount code generation (every nth order)
- Admin statistics endpoint
- Unit tests included

## Architecture

- `main.py`: API endpoints and route handlers
- `models.py`: Pydantic data models
- `discount_service.py`: Discount code generation and validation
- `order_service.py`: Order management and business logic
- `test_api.py`: Unit tests

## Setup Instructions

1. Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the server:

```bash
python main.py
```

The API will be available at: `http://localhost:8000`

---

## API Endpoints

### Cart Management

- `POST /cart/apply-discount` - Validate discount code

### Checkout

- `POST /checkout` - Process order and apply discount

### Admin

- `POST /admin/generate-discount` - Manually generate discount code
- `GET /admin/stats` - Retrieve store statistics

---

## Running Tests

```bash
pytest test_api.py -v
```

---

## Configuration

You can configure how often discount codes are generated:

```python
discount_service = DiscountService(nth_order=3)  # Every 3rd order
```

---

## Design Decisions

- In-memory storage for orders and discount codes (per assignment)
- Service layer pattern for business logic
- Pydantic models for type-safe validation
- RESTful API design
- Single-use discount codes
