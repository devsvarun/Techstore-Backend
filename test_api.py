import pytest
from fastapi.testclient import TestClient
from main import app, discount_service, order_service

client = TestClient(app)

def setup_function():
    """Reset services before each test"""
    discount_service.discount_codes = []
    order_service.orders = []

def test_root_endpoint():
    """Test the root endpoint returns API information"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_checkout_empty_cart():
    """Test checkout fails with empty cart"""
    response = client.post("/checkout", json={"items": []})
    assert response.status_code == 400

def test_checkout_without_discount():
    """Test successful checkout without discount code"""
    items = [
        {"product_id": 1, "product_name": "Test Product", "quantity": 2, "price": 50.0}
    ]
    
    response = client.post("/checkout", json={"items": items})
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["total"] == 100.0

def test_discount_generation_on_nth_order():
    """Test that discount is generated on every 3rd order"""
    items = [
        {"product_id": 1, "product_name": "Product", "quantity": 1, "price": 100.0}
    ]
    
    # Place 3 orders
    for i in range(3):
        response = client.post("/checkout", json={"items": items})
        data = response.json()
        
        if i == 2:  # 3rd order
            assert data["discount_earned"] is not None
        else:
            assert data["discount_earned"] is None

def test_apply_invalid_discount():
    """Test applying an invalid discount code"""
    response = client.post("/cart/apply-discount", json={"code": "INVALID123"})
    data = response.json()
    assert data["valid"] is False

def test_apply_valid_discount():
    """Test applying a valid discount code"""
    # First generate a discount
    code = discount_service.generate_code(1)
    
    # Try to apply it
    response = client.post("/cart/apply-discount", json={"code": code})
    data = response.json()
    assert data["valid"] is True
    assert data["discount_percentage"] == 10

def test_discount_used_only_once():
    """Test that a discount code can only be used once"""
    items = [
        {"product_id": 1, "product_name": "Product", "quantity": 1, "price": 100.0}
    ]
    
    # Generate a discount
    code = discount_service.generate_code(1)
    
    # Use it in first order
    response = client.post("/checkout", json={"items": items, "discount_code": code})
    assert response.status_code == 200
    
    # Try to use it again
    response = client.post("/checkout", json={"items": items, "discount_code": code})
    assert response.status_code == 400

def test_admin_stats():
    """Test admin stats endpoint"""
    items = [
        {"product_id": 1, "product_name": "Product", "quantity": 2, "price": 50.0}
    ]
    
    # Place an order
    client.post("/checkout", json={"items": items})
    
    # Check stats
    response = client.get("/admin/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["total_items_purchased"] == 2
    assert data["total_purchase_amount"] == 100.0

def test_discount_calculation():
    """Test that 10% discount is calculated correctly"""
    items = [
        {"product_id": 1, "product_name": "Product", "quantity": 1, "price": 100.0}
    ]
    
    # Generate and use a discount
    code = discount_service.generate_code(1)
    response = client.post("/checkout", json={"items": items, "discount_code": code})
    
    data = response.json()
    assert data["discount_applied"] == 10.0
    assert data["total"] == 90.0

if __name__ == "__main__":
    pytest.main([__file__, "-v"])