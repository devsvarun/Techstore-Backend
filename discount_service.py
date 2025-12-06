import uuid
from typing import List, Optional
from datetime import datetime
from models import DiscountCode

class DiscountService:
    """
    Service responsible for managing discount codes.
    Handles generation, validation, and tracking of discount codes.
    """
    
    def __init__(self, nth_order: int = 3):
        """
        Initialize the discount service.
        
        Args:
            nth_order: Every nth order gets a discount code
        """
        self.nth_order = nth_order
        self.discount_codes: List[DiscountCode] = []
    
    def generate_code(self, order_number: int) -> str:
        """
        Generate a new discount code for a specific order.
        
        Args:
            order_number: The order number this code is associated with
            
        Returns:
            The generated discount code
        """
        code = f"SAVE10-{uuid.uuid4().hex[:8].upper()}"
        
        discount = DiscountCode(
            code=code,
            order_number=order_number,
            used=False,
            created_at=datetime.now()
        )
        
        self.discount_codes.append(discount)
        return code
    
    def validate_code(self, code: str) -> bool:
        """
        Check if a discount code is valid and hasn't been used.
        
        Args:
            code: The discount code to validate
            
        Returns:
            True if the code is valid and unused, False otherwise
        """
        for discount in self.discount_codes:
            if discount.code == code and not discount.used:
                return True
        return False
    
    def mark_code_as_used(self, code: str) -> bool:
        """
        Mark a discount code as used after successful checkout.
        
        Args:
            code: The discount code to mark as used
            
        Returns:
            True if the code was found and marked, False otherwise
        """
        for discount in self.discount_codes:
            if discount.code == code:
                discount.used = True
                return True
        return False
    
    def get_all_codes(self) -> List[DiscountCode]:
        """
        Retrieve all discount codes in the system.
        
        Returns:
            List of all discount codes
        """
        return self.discount_codes
    
    def get_available_codes(self) -> List[DiscountCode]:
        """
        Get all unused discount codes.
        
        Returns:
            List of available discount codes
        """
        return [dc for dc in self.discount_codes if not dc.used]