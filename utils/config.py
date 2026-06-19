# utils/config.py

# Country configuration for phone validation
COUNTRY_CONFIG = {
    'IN': {
        'country_code': 'IN',
        'country_name': 'India',
        'phone_length': 10
    },
    'SG': {
        'country_code': 'SG',
        'country_name': 'Singapore',
        'phone_length': 8
    },
    'US': {
        'country_code': 'US',
        'country_name': 'United States',
        'phone_length': 10
    },
    'UK': {
        'country_code': 'UK',
        'country_name': 'United Kingdom',
        'phone_length': 10
    },
    'AU': {
        'country_code': 'AU',
        'country_name': 'Australia',
        'phone_length': 9
    }
}

# Allowed payment modes
ALLOWED_PAYMENT_MODES = ['UPI', 'Card', 'Net Banking', 'Cash', 'Wallet']

# Default chunk size for file splitting
CHUNK_SIZE = 10000

# Required columns for validation
REQUIRED_COLUMNS = [
    'order_id', 'product_id', 'customer_name', 'phone_number',
    'country', 'payment_mode', 'order_date', 'order_time', 'amount'
]