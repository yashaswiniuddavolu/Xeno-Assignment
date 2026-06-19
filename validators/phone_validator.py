# validators/phone_validator.py
import pandas as pd  # ADD THIS IMPORT
import re
from utils.config import COUNTRY_CONFIG

class PhoneValidator:
    """Phone number validation with country-specific rules"""
    
    def __init__(self):
        self.country_config = COUNTRY_CONFIG
    
    def clean_phone_number(self, phone):
        """Remove spaces and special characters from phone number"""
        if pd.isna(phone):
            return ''
        # Remove spaces and special characters, keep only digits
        cleaned = re.sub(r'[\s+\-()]', '', str(phone))
        return cleaned
    
    def validate(self, phone, country):
        """
        Validate phone number based on country rules
        
        Args:
            phone: Phone number to validate
            country: Country code (e.g., 'IN', 'SG')
            
        Returns:
            str: 'Valid' or 'Invalid'
        """
        # Check for null values
        if pd.isna(phone) or pd.isna(country):
            return 'Invalid'
        
        # Clean the phone number
        cleaned_phone = self.clean_phone_number(phone)
        
        # Check if it contains only digits
        if not cleaned_phone.isdigit():
            return 'Invalid'
        
        # Get country configuration
        country_config = self.country_config.get(country.upper())
        if not country_config:
            return 'Invalid'
        
        # Check phone length
        expected_length = country_config.get('phone_length')
        if len(cleaned_phone) != expected_length:
            return 'Invalid'
        
        return 'Valid'