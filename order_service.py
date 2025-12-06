import uuid
from typing import List
from datetime import datetime
from models import Order, CartItem
from discount_service import DiscountService

class OrderService:
    """
    Service responsible for managing orders and determining
    when discount codes should be generated.
    """
    
    def __init__(self, discount_service: DiscountService):
        """
        Initialize the order service.
        
        Args:
            discount_service: Instance of DiscountService for discount logic
        """
        self.orders: List[Order] = []
        self.discount_service = discount_service
    
    def create_order(
        self,
        items: List[CartItem],
        subtotal: float,
        discount_code: str,
        discount_amount: float,
        total: float
    ) -> Order:
        """
        Create a new order in the system.
        
        Args:
            items: List of items in the order
            subtotal: Order subtotal before discount
            discount_code: Applied discount code (if any)
            discount_amount: Amount discounted
            total: Final order total
            
        Returns:
            The created Order object
        """
        order_number = len(self.orders) + 1
        
        order = Order(
            order_id=str(uuid.uuid4()),
            order_number=order_number,
            items=items,
            subtotal=subtotal,
            discount_code=discount_code,
            discount_amount=discount_amount,
            total=total,
            created_at=datetime.now()
        )
        
        self.orders.append(order)
        return order
    
    def should_generate_discount(self) -> bool:
        """
        Determine if the current order count warrants generating a discount.
        
        Returns:
            True if a discount should be generated, False otherwise
        """
        order_count = len(self.orders)
        nth = self.discount_service.nth_order
        
        return order_count > 0 and order_count % nth == 0
    
    def get_order_count(self) -> int:
        """
        Get the total number of orders placed.
        
        Returns:
            Total order count
        """
        return len(self.orders)
    
    def get_all_orders(self) -> List[Order]:
        """
        Retrieve all orders in the system.
        
        Returns:
            List of all orders
        """
        return self.orders
    
    def get_order_by_id(self, order_id: str) -> Order:
        """
        Find an order by its ID.
        
        Args:
            order_id: The unique order identifier
            
        Returns:
            The Order object if found, None otherwise
        """
        for order in self.orders:
            if order.order_id == order_id:
                return order
        return None