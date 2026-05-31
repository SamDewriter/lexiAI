from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
from tqdm import tqdm   # Task 8 requirement: progress bar

# Load environment variables from .env
load_dotenv()

#Task 6 : step 3 # Build DATABASE_URL dynamically from .env values
DATABASE_URL = (
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

# Create SQLAlchemy engine
engine = create_engine(DATABASE_URL)

# Task 8 — Load data in batches
# Steps:
# 1. Add chunksize parameter (default 10,000)
# 2. Use df.to_sql(..., chunksize=chunksize)
# 3. Wrap loading in tqdm progress bar
# 4. First chunk uses replace, subsequent chunks use append

def load_to_postgres(df, table_name, chunksize=10000):
    total_rows = len(df)
    total_chunks = (total_rows // chunksize) + 1

    # Progress bar showing chunk count
    pbar = tqdm(total=total_chunks, desc=f"Loading {table_name}", unit="chunk")

    # Write DataFrame in chunks
    for i, start in enumerate(range(0, total_rows, chunksize)):
        chunk = df.iloc[start:start + chunksize]

        if i == 0:
            # First chunk resets the table
            chunk.to_sql(
                table_name,
                engine,
                if_exists='replace',
                index=False
            )
        else:
            # Remaining chunks append
            chunk.to_sql(
                table_name,
                engine,
                if_exists='append',
                index=False
            )

        pbar.update(1)

    pbar.close()
    
    print("Data load completed successfully!")