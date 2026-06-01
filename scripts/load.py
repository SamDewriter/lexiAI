from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
import pandas as pd
from tqdm import tqdm

load_dotenv()
DATABASE_URL = (
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

engine = create_engine(DATABASE_URL)


def load_to_postgres(df, table_name, chunksize=10000):
    """
    Load DataFrame to PostgreSQL in batches with progress bar.
    
    Args:
        df: DataFrame to load
        table_name: Target table name
        chunksize: Number of rows per batch (default: 10000)
    """
    total_rows = len(df)
    total_chunks = (total_rows + chunksize - 1) // chunksize
    
    with tqdm(total=total_chunks, desc=f"Loading {table_name}", unit="chunks") as pbar:
        for i in range(0, total_rows, chunksize):
            chunk = df.iloc[i:i + chunksize]
            
            # First chunk: replace table; subsequent chunks: append
            if_exists = 'replace' if i == 0 else 'append'
            chunk.to_sql(
                table_name,
                engine,
                if_exists=if_exists,
                index=False
            )
            pbar.update(1)