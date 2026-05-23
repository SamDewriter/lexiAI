from sqlalchemy import create_engine


DATABASE_URL = (
    'postgresql://postgres:postgres@localhost:5432/lexiai'
)


engine = create_engine(DATABASE_URL)



def load_to_postgres(df, table_name):
    df.to_sql(
        table_name,
        engine,
        if_exists='replace',
        index=False
    )