# validators/integrity_validator.py
import pandas as pd
import numpy as np
from utils.config import ALLOWED_PAYMENT_MODES

class IntegrityValidator:
    """Data integrity validation checks"""
    
    def __init__(self):
        self.allowed_payment_modes = ALLOWED_PAYMENT_MODES
    
    def validate_missing_values(self, row):
        """Check for missing values in required fields"""
        required_fields = ['order_id', 'product_id', 'customer_name', 
                          'phone_number', 'country', 'payment_mode', 
                          'order_date', 'order_time', 'amount']
        
        for field in required_fields:
            if field not in row.index:
                return False
            if pd.isna(row[field]) or str(row[field]).strip() == '':
                return False
        return True
    
    def validate_duplicate_order_id(self, row, df):
        """Check for duplicate order_id"""
        if 'order_id' not in row.index:
            return True
        
        order_id = row['order_id']
        if pd.isna(order_id):
            return False
        
        # Count occurrences of this order_id in the entire dataset
        duplicates = df[df['order_id'] == order_id]
        return len(duplicates) <= 1
    
    def validate_amount(self, row):
        """Check if amount is positive"""
        if 'amount' not in row.index:
            return True
        
        amount = row['amount']
        if pd.isna(amount):
            return False
        
        try:
            return float(amount) > 0
        except (ValueError, TypeError):
            return False
    
    def validate_payment_mode(self, row):
        """Check if payment mode is allowed"""
        if 'payment_mode' not in row.index:
            return True
        
        mode = str(row['payment_mode']).strip()
        if mode == '' or pd.isna(row['payment_mode']):
            return False
        
        return mode in self.allowed_payment_modes
    
    def validate_all(self, row, df):
        """
        Run all integrity checks
        
        Args:
            row: Single row of data
            df: Full dataset for duplicate checking
            
        Returns:
            str: 'Valid' or 'Invalid'
        """
        checks = [
            self.validate_missing_values(row),
            self.validate_duplicate_order_id(row, df),
            self.validate_amount(row),
            self.validate_payment_mode(row)
        ]
        
        return 'Valid' if all(checks) else 'Invalid'