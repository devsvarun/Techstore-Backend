from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import CheckoutRequest
from discount_service import DiscountService
from order_service import OrderService

app = FastAPI(title="Techstore API", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
discount_service = DiscountService(nth_order=3)
order_service = OrderService(discount_service)

@app.get("/")
def read_root():
    return {
        "message": "Techstore API",
        "version": "1.0.0",
        "endpoints": {
            "cart": "/cart/apply-discount",
            "checkout": "/checkout",
            "admin_generate": "/admin/generate-discount",
            "admin_stats": "/admin/stats"
        }
    }

@app.post("/cart/apply-discount")
def apply_discount_to_cart(request: dict):
    """
    Validates if a discount code can be applied to the cart.
    Returns the discount status and validity.
    """
    code = request.get("code", "").strip()
    
    if not code:
        raise HTTPException(status_code=400, detail="Discount code is required")
    
    is_valid = discount_service.validate_code(code)
    
    return {
        "valid": is_valid,
        "code": code,
        "discount_percentage": 10 if is_valid else 0,
        "message": "Discount code is valid" if is_valid else "Invalid or already used discount code"
    }

@app.post("/checkout")
def checkout(request: CheckoutRequest):
    """
    Process checkout with optional discount code.
    Creates an order and potentially generates a new discount code.
    """
    if not request.items or len(request.items) == 0:
        raise HTTPException(status_code=400, detail="Cart is empty")
    
    # Calculate order totals
    subtotal = sum(item.price * item.quantity for item in request.items)
    discount_amount = 0.0
    
    # Validate and apply discount if provided
    if request.discount_code:
        if not discount_service.validate_code(request.discount_code):
            raise HTTPException(status_code=400, detail="Invalid or expired discount code")
        
        discount_amount = subtotal * 0.10
        discount_service.mark_code_as_used(request.discount_code)
    
    final_total = subtotal - discount_amount
    
    # Create the order
    order = order_service.create_order(
        items=request.items,
        subtotal=subtotal,
        discount_code=request.discount_code,
        discount_amount=discount_amount,
        total=final_total
    )
    
    # Check if this order earns a discount
    new_discount_code = None
    if order_service.should_generate_discount():
        new_discount_code = discount_service.generate_code(order.order_number)
    
    return {
        "success": True,
        "order_id": order.order_id,
        "order_number": order.order_number,
        "total": final_total,
        "discount_applied": discount_amount,
        "discount_earned": new_discount_code
    }

@app.post("/admin/generate-discount")
def generate_discount_code():
    """
    Admin endpoint to manually generate a discount code.
    This is useful for testing or special promotions.
    """
    current_order_count = order_service.get_order_count()
    
    if current_order_count == 0:
        raise HTTPException(
            status_code=400, 
            detail="No orders have been placed yet. Cannot generate discount code."
        )
    
    # Generate code for the current order count
    code = discount_service.generate_code(current_order_count)
    
    return {
        "success": True,
        "code": code,
        "message": f"Discount code generated for order #{current_order_count}"
    }

@app.get("/admin/stats")
def get_admin_stats():
    """
    Admin endpoint to retrieve store statistics including:
    - Total items purchased
    - Total purchase amount
    - List of discount codes
    - Total discount amount
    """
    orders = order_service.get_all_orders()
    discount_codes = discount_service.get_all_codes()
    
    total_items = sum(
        sum(item.quantity for item in order.items) 
        for order in orders
    )
    
    total_revenue = sum(order.total for order in orders)
    total_discounts = sum(order.discount_amount for order in orders)
    
    return {
        "total_orders": len(orders),
        "total_items_purchased": total_items,
        "total_purchase_amount": total_revenue,
        "total_discount_amount": total_discounts,
        "discount_codes": [
            {
                "code": dc.code,
                "used": dc.used,
                "order_number": dc.order_number
            }
            for dc in discount_codes
        ]
    }