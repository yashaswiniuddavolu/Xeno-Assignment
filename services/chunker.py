# services/chunker.py
import pandas as pd
import math

class DataChunker:
    """Split large datasets into smaller chunks"""
    
    def __init__(self, chunk_size=10000):
        """
        Initialize chunker with chunk size
        
        Args:
            chunk_size: Number of rows per chunk (default: 10000)
        """
        self.chunk_size = chunk_size
    
    def split_dataframe(self, df):
        """
        Split DataFrame into chunks
        
        Args:
            df: DataFrame to split
            
        Returns:
            list: List of chunk DataFrames
        """
        if df is None or len(df) == 0:
            return []
        
        total_rows = len(df)
        num_chunks = math.ceil(total_rows / self.chunk_size)
        
        chunks = []
        for i in range(num_chunks):
            start_idx = i * self.chunk_size
            end_idx = min((i + 1) * self.chunk_size, total_rows)
            chunk = df.iloc[start_idx:end_idx].copy()
            chunks.append(chunk)
        
        return chunks
    
    def get_chunk_info(self, df):
        """
        Get information about chunking
        
        Args:
            df: DataFrame to analyze
            
        Returns:
            dict: Chunking information
        """
        if df is None or len(df) == 0:
            return {'total_rows': 0, 'chunk_size': self.chunk_size, 'num_chunks': 0}
        
        total_rows = len(df)
        num_chunks = math.ceil(total_rows / self.chunk_size)
        
        return {
            'total_rows': total_rows,
            'chunk_size': self.chunk_size,
            'num_chunks': num_chunks,
            'rows_per_chunk': [min(self.chunk_size, total_rows - i * self.chunk_size) 
                              for i in range(num_chunks)]
        }