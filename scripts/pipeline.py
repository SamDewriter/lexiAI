from ingest import load_data
from validate import (
    validate_documents,
    validate_chunks
)
from transform import (
    clean_documents,
    clean_chunks,
    build_training_dataset
)
from load import load_to_postgres


legal_documents, extracted_chunks, retrieval_logs = load_data()


print(validate_documents(legal_documents))
print(validate_chunks(extracted_chunks))


legal_documents = clean_documents(
    legal_documents
)


extracted_chunks = clean_chunks(
    extracted_chunks
)


training_dataset = build_training_dataset(
    legal_documents,
    extracted_chunks
)


load_to_postgres(
    legal_documents,
    'legal_documents'
)

load_to_postgres(
    extracted_chunks,
    'extracted_chunks'
)

load_to_postgres(
    retrieval_logs,
    'retrieval_logs'
)

load_to_postgres(
    training_dataset,
    'training_dataset'
)


print('Pipeline executed successfully.')