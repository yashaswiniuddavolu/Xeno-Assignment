# app.py
import streamlit as st
import pandas as pd
import os
from datetime import datetime
import io

# Import custom modules
from validators.phone_validator import PhoneValidator
from validators.date_validator import DateValidator
from validators.integrity_validator import IntegrityValidator
from services.cleaner import DataCleaner
from services.chunker import DataChunker
from utils.config import COUNTRY_CONFIG, ALLOWED_PAYMENT_MODES, CHUNK_SIZE

# Page configuration
st.set_page_config(
    page_title="Transaction Data Validator",
    page_icon="✅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .section-header {
        font-size: 1.5rem;
        color: #2c3e50;
        margin-top: 1.5rem;
        margin-bottom: 0.5rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    .stButton button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
    }
    .stButton button:hover {
        background-color: #145a8a;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.title("📊 Navigation")
page = st.sidebar.radio(
    "Go to",
    ["🏠 Dashboard", "📁 Upload & Validate", "📋 Invalid Records", "🧹 Data Cleaning", "📥 Downloads"]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "**Transaction Data Validator**\n\n"
    "Upload your transaction CSV file for validation, cleaning, and processing.\n\n"
    "Built with Streamlit & Pandas"
)

# Initialize session state
if 'uploaded_file' not in st.session_state:
    st.session_state.uploaded_file = None
if 'df' not in st.session_state:
    st.session_state.df = None
if 'validated_df' not in st.session_state:
    st.session_state.validated_df = None
if 'cleaned_df' not in st.session_state:
    st.session_state.cleaned_df = None
if 'invalid_df' not in st.session_state:
    st.session_state.invalid_df = None

# Required columns
REQUIRED_COLUMNS = [
    'order_id', 'product_id', 'customer_name', 'phone_number',
    'country', 'payment_mode', 'order_date', 'order_time', 'amount'
]

def load_sample_data():
    """Generate sample transaction data if no file is uploaded"""
    sample_data = {
        'order_id': [1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010],
        'product_id': ['P001', 'P002', 'P003', 'P004', 'P005', 'P006', 'P007', 'P008', 'P009', 'P010'],
        'customer_name': ['Raj Kumar', 'Priya Sharma', 'Amit Singh', 'Neha Patel', 'Vikram Reddy',
                         'Ananya Gupta', 'Suresh Nair', 'Meera Iyer', 'Ravi Desai', 'Kavya Menon'],
        'phone_number': ['9876543210', '8765432109', '7654321098', '6543210987', '5432109876',
                        '4321098765', '3210987654', '2109876543', '1098765432', '987654321'],
        'country': ['IN', 'IN', 'IN', 'IN', 'IN', 'SG', 'SG', 'IN', 'IN', 'IN'],
        'payment_mode': ['UPI', 'Card', 'Net Banking', 'Cash', 'Wallet',
                        'UPI', 'Card', 'Cash', 'UPI', 'Invalid_Mode'],
        'order_date': ['2024-01-15', '15-01-2024', '2024/01/15', '2024-01-15', '2024-01-16',
                      '2024-01-16', '2024-01-17', '2024-01-17', '2024-01-18', '2024-01-18'],
        'order_time': ['10:30:00', '11:45:30', '14:20:15', '09:15:00', '16:00:00',
                      '17:30:45', '18:20:10', '19:45:30', '20:10:00', '21:30'],
        'amount': [1500.50, 2500.00, 3000.75, 1200.00, 4500.00,
                  5500.25, 6000.00, 3500.00, -500.00, 2800.00]
    }
    return pd.DataFrame(sample_data)

def display_file_info(df, filename):
    """Display uploaded file information"""
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📄 File Name", filename)
    with col2:
        st.metric("📊 Rows", df.shape[0])
    with col3:
        st.metric("📋 Columns", df.shape[1])
    with col4:
        # Calculate file size (approx)
        buffer = io.StringIO()
        df.info(buf=buffer)
        size = buffer.getvalue().count('\n') * 0.1  # Rough estimate
        st.metric("💾 Size", f"{size:.2f} KB")

def validate_dataset(df):
    """Run all validations on the dataset"""
    st.markdown('<div class="section-header">🔍 Validation Results</div>', unsafe_allow_html=True)
    
    # Check required columns
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        st.error(f"❌ Missing required columns: {', '.join(missing_cols)}")
        return df, pd.DataFrame()
    
    # Initialize validators
    phone_validator = PhoneValidator()
    date_validator = DateValidator()
    integrity_validator = IntegrityValidator()
    
    # Create a copy for validation
    result_df = df.copy()
    
    # Phone validation
    result_df['phone_validation_status'] = result_df.apply(
        lambda row: phone_validator.validate(row['phone_number'], row['country']),
        axis=1
    )
    
    # Date validation
    result_df['date_validation_status'] = result_df['order_date'].apply(
        date_validator.validate
    )
    
    # Time validation
    result_df['time_validation_status'] = result_df['order_time'].apply(
        date_validator.validate_time
    )
    
    # Integrity validation
    result_df['integrity_status'] = result_df.apply(
        lambda row: integrity_validator.validate_all(row, df), axis=1
    )
    
    # Determine overall validity
    result_df['overall_valid'] = result_df.apply(
        lambda row: (row['phone_validation_status'] == 'Valid' and
                    row['date_validation_status'] == 'Valid' and
                    row['time_validation_status'] == 'Valid' and
                    row['integrity_status'] == 'Valid'),
        axis=1
    )
    
    return result_df, result_df[result_df['overall_valid'] == False]

def display_validation_summary(df):
    """Display validation summary metrics and charts"""
    st.markdown('<div class="section-header">📊 Validation Summary</div>', unsafe_allow_html=True)
    
    total = len(df)
    valid = df['overall_valid'].sum()
    invalid = total - valid
    duplicates = df.duplicated('order_id').sum()
    missing = df.isnull().sum().sum()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("📊 Total Records", total)
    with col2:
        st.metric("✅ Valid", valid, delta=f"{(valid/total*100):.1f}%" if total > 0 else "0%")
    with col3:
        st.metric("❌ Invalid", invalid, delta=f"{(invalid/total*100):.1f}%" if total > 0 else "0%")
    with col4:
        st.metric("🔄 Duplicates", duplicates)
    with col5:
        st.metric("📭 Missing Values", missing)
    
    # Charts
    col1, col2 = st.columns(2)
    with col1:
        # Validation status pie chart
        status_counts = df['overall_valid'].value_counts().rename({True: 'Valid', False: 'Invalid'})
        st.write("**Validation Status Distribution**")
        st.bar_chart(status_counts)
    
    with col2:
        # Validation details
        validation_errors = []
        if df['phone_validation_status'].value_counts().get('Invalid', 0) > 0:
            validation_errors.append('Phone')
        if df['date_validation_status'].value_counts().get('Invalid', 0) > 0:
            validation_errors.append('Date')
        if df['time_validation_status'].value_counts().get('Invalid', 0) > 0:
            validation_errors.append('Time')
        if df['integrity_status'].value_counts().get('Invalid', 0) > 0:
            validation_errors.append('Integrity')
        
        if validation_errors:
            st.warning(f"⚠️ Validation errors found in: {', '.join(validation_errors)}")
        else:
            st.success("✅ All validations passed!")

def main():
    st.markdown('<div class="main-header">✅ Transaction Data Validation Platform</div>', unsafe_allow_html=True)
    st.markdown("Upload your transaction dataset for validation, cleaning, and processing.")
    
    if page == "🏠 Dashboard":
        st.markdown('<div class="section-header">📊 Platform Overview</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("""
            <div class="metric-card">
                <h3>📤 Upload</h3>
                <p>Upload CSV files with transaction data</p>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div class="metric-card">
                <h3>✅ Validate</h3>
                <p>Phone, Date, Time & Integrity checks</p>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown("""
            <div class="metric-card">
                <h3>🧹 Clean</h3>
                <p>Remove invalid records & download</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("### 🚀 Quick Start Guide")
        st.markdown("""
        1. Go to **Upload & Validate** section
        2. Upload your CSV file or use sample data
        3. View validation results and summary
        4. Check invalid records in the **Invalid Records** section
        5. Clean your data in the **Data Cleaning** section
        6. Download cleaned data from the **Downloads** section
        """)
        
        if st.button("📊 Load Sample Data"):
            sample_df = load_sample_data()
            st.session_state.df = sample_df
            st.session_state.uploaded_file = "sample_data.csv"
            st.success("✅ Sample data loaded successfully!")
            st.rerun()
    
    elif page == "📁 Upload & Validate":
        st.markdown('<div class="section-header">📁 Upload Your Dataset</div>', unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type=['csv'],
            help="Upload a CSV file with transaction data"
        )
        
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                st.session_state.df = df
                st.session_state.uploaded_file = uploaded_file.name
                st.success(f"✅ File '{uploaded_file.name}' uploaded successfully!")
                
                # Display file info
                display_file_info(df, uploaded_file.name)
                
                # Validate dataset
                validated_df, invalid_df = validate_dataset(df)
                st.session_state.validated_df = validated_df
                st.session_state.invalid_df = invalid_df
                
                # Display summary
                display_validation_summary(validated_df)
                
                # Show sample of validated data
                with st.expander("📊 View Validated Data Sample"):
                    st.dataframe(validated_df.head(10), use_container_width=True)
                
            except Exception as e:
                st.error(f"❌ Error processing file: {str(e)}")
        
        else:
            if st.session_state.df is not None and st.session_state.uploaded_file is not None:
                st.info(f"Currently using: {st.session_state.uploaded_file}")
                display_file_info(st.session_state.df, st.session_state.uploaded_file)
                
                if st.button("🔄 Re-validate Dataset"):
                    validated_df, invalid_df = validate_dataset(st.session_state.df)
                    st.session_state.validated_df = validated_df
                    st.session_state.invalid_df = invalid_df
                    display_validation_summary(validated_df)
                    st.rerun()
            else:
                st.info("👆 Upload a CSV file or load sample data from the Dashboard")
                if st.button("📊 Load Sample Data"):
                    sample_df = load_sample_data()
                    st.session_state.df = sample_df
                    st.session_state.uploaded_file = "sample_data.csv"
                    st.rerun()
    
    elif page == "📋 Invalid Records":
        st.markdown('<div class="section-header">📋 Invalid Records</div>', unsafe_allow_html=True)
        
        if st.session_state.invalid_df is not None and len(st.session_state.invalid_df) > 0:
            st.warning(f"⚠️ Found {len(st.session_state.invalid_df)} invalid records")
            
            # Add error reason column
            error_df = st.session_state.invalid_df.copy()
            error_df['error_reason'] = error_df.apply(lambda row: 
                '; '.join([reason for reason in [
                    'Invalid Phone' if row['phone_validation_status'] == 'Invalid' else '',
                    'Invalid Date' if row['date_validation_status'] == 'Invalid' else '',
                    'Invalid Time' if row['time_validation_status'] == 'Invalid' else '',
                    'Integrity Issue' if row['integrity_status'] == 'Invalid' else ''
                ] if reason != '']), axis=1
            )
            
            st.dataframe(error_df, use_container_width=True)
            
            # Error distribution
            error_counts = {
                'Invalid Phone': error_df['phone_validation_status'].value_counts().get('Invalid', 0),
                'Invalid Date': error_df['date_validation_status'].value_counts().get('Invalid', 0),
                'Invalid Time': error_df['time_validation_status'].value_counts().get('Invalid', 0),
                'Integrity Issue': error_df['integrity_status'].value_counts().get('Invalid', 0)
            }
            st.bar_chart(pd.DataFrame(error_counts.items(), columns=['Error Type', 'Count']).set_index('Error Type'))
            
        else:
            st.success("✅ No invalid records found! All data is valid.")
    
    elif page == "🧹 Data Cleaning":
        st.markdown('<div class="section-header">🧹 Data Cleaning Module</div>', unsafe_allow_html=True)
        
        if st.session_state.validated_df is not None:
            cleaner = DataCleaner()
            
            st.info(f"Original Row Count: {len(st.session_state.validated_df)}")
            
            # Clean the data
            cleaned_df, removed_count = cleaner.clean_data(st.session_state.validated_df)
            st.session_state.cleaned_df = cleaned_df
            
            st.success(f"✅ Cleaned Row Count: {len(cleaned_df)}")
            st.metric("🗑️ Removed Records", removed_count)
            
            st.markdown("### 📊 Cleaning Summary")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Original Records", len(st.session_state.validated_df))
            with col2:
                st.metric("Cleaned Records", len(cleaned_df))
            
            st.markdown("### 📋 Cleaned Data Preview")
            st.dataframe(cleaned_df.head(10), use_container_width=True)
            
        else:
            st.warning("⚠️ Please validate a dataset first in the 'Upload & Validate' section")
    
    elif page == "📥 Downloads":
        st.markdown('<div class="section-header">📥 Download Processed Data</div>', unsafe_allow_html=True)
        
        if st.session_state.cleaned_df is not None:
            st.markdown("### 📊 Cleaned Dataset")
            st.download_button(
                label="📥 Download Cleaned CSV",
                data=st.session_state.cleaned_df.to_csv(index=False).encode('utf-8'),
                file_name="cleaned_transactions.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        if st.session_state.invalid_df is not None and len(st.session_state.invalid_df) > 0:
            st.markdown("### 📋 Invalid Records")
            st.download_button(
                label="📥 Download Invalid Records CSV",
                data=st.session_state.invalid_df.to_csv(index=False).encode('utf-8'),
                file_name="invalid_records.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        st.markdown("---")
        st.markdown("### 🔪 File Splitter (Chunking)")
        
        split_df = st.session_state.cleaned_df if st.session_state.cleaned_df is not None else st.session_state.df
        
        if split_df is not None and len(split_df) > 0:
            chunk_size = st.number_input(
                "Rows per chunk",
                min_value=100,
                max_value=100000,
                value=CHUNK_SIZE,
                step=1000
            )
            
            if st.button("🔪 Split into Chunks"):
                chunker = DataChunker(chunk_size=chunk_size)
                chunks = chunker.split_dataframe(split_df)
                
                st.success(f"✅ Data split into {len(chunks)} chunks")
                
                for i, chunk in enumerate(chunks, 1):
                    st.download_button(
                        label=f"📥 Download Chunk {i} ({len(chunk)} rows)",
                        data=chunk.to_csv(index=False).encode('utf-8'),
                        file_name=f"chunk_{i}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
        else:
            st.info("No data available for splitting. Upload or clean data first.")

if __name__ == "__main__":
    main()