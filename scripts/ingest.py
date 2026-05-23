import pandas as pd


def load_data():
    legal_documents = pd.read_csv(
        'raw_data/legal_documents.csv'
    )

    extracted_chunks = pd.read_csv(
        'raw_data/extracted_chunks.csv'
    )

    retrieval_logs = pd.read_csv(
        'raw_data/retrieval_logs.csv'
    )

    return (
        legal_documents,
        extracted_chunks,
        retrieval_logs
    )