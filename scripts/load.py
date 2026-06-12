from tqdm import tqdm
import math

from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = (
    f"postgresql://{os.getenv('DB_USER')}:"
    f"{os.getenv('DB_PASSWORD')}@"
    f"{os.getenv('DB_HOST')}:"
    f"{os.getenv('DB_PORT')}/"
    f"{os.getenv('DB_NAME')}"
)


engine = create_engine(DATABASE_URL)


def load_to_postgres(
    df,
    table_name,
    chunksize=10000
):

    total_chunks = math.ceil(
        len(df) / chunksize
    )

    for chunk_num in tqdm(
        range(total_chunks),
        desc=f"Loading {table_name}"
    ):

        start = chunk_num * chunksize
        end = start + chunksize

        chunk_df = df.iloc[start:end]

        if chunk_num == 0:
            if_exists = "replace"
        else:
            if_exists = "append"

        chunk_df.to_sql(
            table_name,
            engine,
            if_exists=if_exists,
            index=False
        )