import logging
import os

from ingest import load_data
from validate import (
    validate_retrieval_logs,
    validate_documents,
    validate_chunks,
    save_quality_report
)

from transform import (
    clean_documents,
    clean_chunks,
    clean_retrieval_logs,
    build_training_dataset
)
from load import load_to_postgres


def setup_logger():
    os.makedirs('logs', exist_ok=True)
    logger = logging.getLogger('pipeline')
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '[%(asctime)s] %(levelname)s — %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console = logging.StreamHandler()
        console.setFormatter(formatter)
        file_handler = logging.FileHandler('logs/pipeline.log')
        file_handler.setFormatter(formatter)
        logger.addHandler(console)
        logger.addHandler(file_handler)
    return logger


logger = setup_logger()


legal_documents, extracted_chunks, retrieval_logs = load_data()

logger.info(f"Loaded {len(legal_documents)} documents")
logger.info(f"Loaded {len(extracted_chunks)} chunks")
logger.info(f"Loaded {len(retrieval_logs)} retrieval logs")

raw_docs_report = validate_documents(legal_documents)
logger.info(f"Documents validation before cleaning: {raw_docs_report}")

raw_chunks_report = validate_chunks(extracted_chunks)
logger.info(f"Chunks validation before cleaning: {raw_chunks_report}")

raw_logs_report = validate_retrieval_logs(retrieval_logs, legal_documents)
logger.info(f"Retrieval logs validation before cleaning: {raw_logs_report}")

before_docs = len(legal_documents)
before_chunks = len(extracted_chunks)
before_logs = len(retrieval_logs)
logger.info(f"Before cleaning - Documents: {before_docs}, Chunks: {before_chunks}, Logs: {before_logs}")

legal_documents = clean_documents(legal_documents)
extracted_chunks = clean_chunks(extracted_chunks)
retrieval_logs = clean_retrieval_logs(
    retrieval_logs,
    valid_doc_ids=set(legal_documents['document_id'])
)
training_dataset = build_training_dataset(
    legal_documents,
    extracted_chunks
)

after_docs = len(legal_documents)
after_chunks = len(extracted_chunks)
after_logs = len(retrieval_logs)

logger.info(f"Cleaned documents: {before_docs} → {after_docs} rows")
logger.info(f"Cleaned chunks: {before_chunks} → {after_chunks} rows")
logger.info(f"Cleaned retrieval logs: {before_logs} → {after_logs} rows")

quality_report = {
    "legal_documents": {
        "before_rows": before_docs,
        "after_rows": after_docs,
        "validation_before": raw_docs_report,
        "validation_after": validate_documents(legal_documents)
    },
    "extracted_chunks": {
        "before_rows": before_chunks,
        "after_rows": after_chunks,
        "validation_before": raw_chunks_report,
        "validation_after": validate_chunks(extracted_chunks)
    },
    "retrieval_logs": {
        "before_rows": before_logs,
        "after_rows": after_logs,
        "validation_before": raw_logs_report,
        "validation_after": validate_retrieval_logs(retrieval_logs, legal_documents)
    }
}
report_path = os.path.join('reports', 'quality_report.json')

save_quality_report(quality_report, report_path)
logger.info(f"Quality report saved to {report_path}")

load_to_postgres(legal_documents, 'legal_documents')
load_to_postgres(extracted_chunks, 'extracted_chunks')
load_to_postgres(retrieval_logs, 'retrieval_logs')
load_to_postgres(training_dataset, 'training_dataset')

logger.info("Pipeline executed successfully.")