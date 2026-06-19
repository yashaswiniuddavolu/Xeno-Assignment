# README.md

# Transaction Data Validation Platform

A complete web-based application for validating, cleaning, and processing transaction datasets. Built with Streamlit and Python.

## Features

- **File Upload**: Upload CSV files with transaction data
- **Validation**: Phone number, date, time, and integrity validation
- **Dashboard**: Visual summary with metrics and charts
- **Data Cleaning**: Remove invalid records and duplicates
- **Download**: Export cleaned data and invalid records
- **File Splitting**: Split large files into smaller chunks

## Tech Stack

- **Frontend**: Streamlit
- **Backend**: Python
- **Data Processing**: Pandas
- **Deployment**: Streamlit Community Cloud

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/transaction-validator.git
cd transaction-validator


...
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m streamlit run app.py