# validators/date_validator.py
import pandas as pd
from datetime import datetime
import re

class DateValidator:
    """Date and time validation"""
    
    def __init__(self):
        self.date_formats = ['%Y-%m-%d', '%d-%m-%Y']
        self.time_format = '%H:%M:%S'
    
    def validate(self, date_str):
        """
        Validate date string against accepted formats
        
        Args:
            date_str: Date string to validate
            
        Returns:
            str: 'Valid' or 'Invalid'
        """
        if pd.isna(date_str):
            return 'Invalid'
        
        date_str = str(date_str).strip()
        
        # Try each accepted format
        for fmt in self.date_formats:
            try:
                datetime.strptime(date_str, fmt)
                return 'Valid'
            except ValueError:
                continue
        
        return 'Invalid'
    
    def validate_time(self, time_str):
        """
        Validate time string against accepted format
        
        Args:
            time_str: Time string to validate
            
        Returns:
            str: 'Valid' or 'Invalid'
        """
        if pd.isna(time_str):
            return 'Invalid'
        
        time_str = str(time_str).strip()
        
        try:
            datetime.strptime(time_str, self.time_format)
            return 'Valid'
        except ValueError:
            return 'Invalid'