from ingest import load_data
import logging
from pathlib import Path

Path("logs").mkdir(
    exist_ok=True
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/pipeline.log"),
        logging.StreamHandler()
    ]
)

from validate import (
    validate_documents,
    validate_chunks,
    validate_retrieval_logs,
    save_quality_report
)
from transform import (
    clean_documents,
    clean_chunks,
    clean_retrieval_logs,
    build_training_dataset
)
from load import load_to_postgres


legal_documents, extracted_chunks, retrieval_logs = load_data()

logging.info(
    f"Loaded {len(legal_documents)} documents"
)

logging.info(
    f"Loaded {len(extracted_chunks)} chunks"
)

logging.info(
    f"Loaded {len(retrieval_logs)} retrieval logs"
)

documents_before = len(legal_documents)
chunks_before = len(extracted_chunks)
retrieval_before = len(retrieval_logs)

documents_report = validate_documents(legal_documents)

chunks_report = validate_chunks(extracted_chunks)

retrieval_report = validate_retrieval_logs(retrieval_logs,legal_documents)

logging.info(
    f"Document validation: {documents_report}"
)

logging.info(
    f"Chunk validation: {chunks_report}")

logging.info(
    f"Retrieval validation: {retrieval_report}")

legal_documents = clean_documents(legal_documents)


extracted_chunks = clean_chunks(extracted_chunks)

retrieval_logs = clean_retrieval_logs(
    retrieval_logs,
    valid_doc_ids=set(
        legal_documents['document_id']
    )
)

documents_after = len(legal_documents)
chunks_after = len(extracted_chunks)
retrieval_after = len(retrieval_logs)

logging.info(
    f"Cleaned documents: {documents_before} -> {documents_after}"
)

logging.info(
    f"Cleaned chunks: {chunks_before} -> {chunks_after}"
)

logging.info(
    f"Cleaned retrieval logs: {retrieval_before} -> {retrieval_after}"
)

training_dataset = build_training_dataset(
    legal_documents,
    extracted_chunks
)

logging.info("Loading legal_documents")
load_to_postgres(
    legal_documents,
    'legal_documents'
)

logging.info("Loading extracted_chunks")

load_to_postgres(
    extracted_chunks,
    'extracted_chunks'
)

logging.info("Loading retrieval_logs")

load_to_postgres(
    retrieval_logs,
    'retrieval_logs'
)

logging.info("Loading training_dataset")

load_to_postgres(
    training_dataset,
    'training_dataset'
)


quality_report = {
    "row_counts": {
        "legal_documents": {
            "before": documents_before,
            "after": documents_after
        },
        "extracted_chunks": {
            "before": chunks_before,
            "after": chunks_after
        },
        "retrieval_logs": {
            "before": retrieval_before,
            "after": retrieval_after
        }
    },
    "validation_reports": {
        "legal_documents": documents_report,
        "extracted_chunks": chunks_report,
        "retrieval_logs": retrieval_report
    }
}

save_quality_report(
    quality_report,
    "reports/quality_report.json"
)

logging.info("Pipeline executed successfully.")