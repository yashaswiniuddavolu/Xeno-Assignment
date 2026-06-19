# services/cleaner.py
import pandas as pd
import re
from validators.phone_validator import PhoneValidator

class DataCleaner:
    """Data cleaning operations"""
    
    def __init__(self):
        self.phone_validator = PhoneValidator()
    
    def clean_data(self, df):
        """
        Clean the dataset by removing invalid records and duplicates
        
        Args:
            df: DataFrame to clean
            
        Returns:
            tuple: (cleaned_df, removed_count)
        """
        if df is None or len(df) == 0:
            return df, 0
        
        # Create a copy
        cleaned_df = df.copy()
        original_count = len(cleaned_df)
        
        # Remove invalid records (where overall_valid is False)
        if 'overall_valid' in cleaned_df.columns:
            cleaned_df = cleaned_df[cleaned_df['overall_valid'] == True]
        
        # Remove duplicate order_id (keep first occurrence)
        if 'order_id' in cleaned_df.columns:
            cleaned_df = cleaned_df.drop_duplicates(subset=['order_id'], keep='first')
        
        # Standardize phone numbers (remove spaces and special characters)
        if 'phone_number' in cleaned_df.columns:
            cleaned_df['phone_number'] = cleaned_df['phone_number'].apply(
                lambda x: self.phone_validator.clean_phone_number(x) if not pd.isna(x) else ''
            )
        
        # Trim spaces from string columns
        string_columns = cleaned_df.select_dtypes(include=['object']).columns
        for col in string_columns:
            cleaned_df[col] = cleaned_df[col].apply(
                lambda x: str(x).strip() if not pd.isna(x) else x
            )
        
        # Remove validation status columns (they're not needed in cleaned data)
        validation_cols = ['phone_validation_status', 'date_validation_status', 
                          'time_validation_status', 'integrity_status', 'overall_valid']
        for col in validation_cols:
            if col in cleaned_df.columns:
                cleaned_df = cleaned_df.drop(columns=[col])
        
        removed_count = original_count - len(cleaned_df)
        
        return cleaned_df, removed_count