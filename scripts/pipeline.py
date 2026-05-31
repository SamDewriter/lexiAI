from validate import validate_retrieval_logs
from transform import clean_retrieval_logs
from validate import save_quality_report
import logging
import os

from ingest import load_data
from validate import (
    validate_documents,
    validate_chunks,
    validate_retrieval_logs      # ← Task 1 step 1
    
)
from transform import (
    clean_documents,
    clean_chunks,
    clean_retrieval_logs,        # ← Task 1 step 1
    build_training_dataset
)
from load import load_to_postgres

# Task 4: stepe 1: Add logging

#Ensure logs directory exists
os.makedirs("logs", exist_ok=True)  # Task 4 step 4 - Create logs directory if it doesn't exist

# Configure logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s — %(levelname)s — %(message)s",
    handlers=[
        logging.FileHandler("logs/pipeline.log", mode="a"),
        logging.StreamHandler()
    ]
)

legal_documents, extracted_chunks, retrieval_logs = load_data()

# Row counts BEFORE cleaning      # Task 2 step 2: Add row counts before cleaning
docs_before = len(legal_documents)
chunks_before = len(extracted_chunks)
logs_before = len(retrieval_logs)

# Task 4  Log the row count of each DataFrame immediately after loading
logging.info(f"Loaded {docs_before} documents")
logging.info(f"Loaded {chunks_before} chunks")
logging.info(f"Loaded {logs_before} retrieval logs")

# Task 1 Step 2: Validate retrieval logs and print the report
retrieval_validation = validate_retrieval_logs(retrieval_logs, legal_documents)
# print(retrieval_validation)
logging.info(f"Retrieval logs validation: {retrieval_validation}") # Task 4 step 2: replace print with Log validation

# Task1 Step 3: Clean retrieval logs-drop orphaned references
retrieval_logs = clean_retrieval_logs(
    retrieval_logs,
    valid_doc_ids=set(legal_documents['document_id'])
)

#print(validate_documents(legal_documents))
logging.info(f"Documents validation: {validate_documents(legal_documents)}") # Task 4 step 2: replace print with Log validation

#print(validate_chunks(extracted_chunks))
logging.info(f"Chunks validation: {validate_chunks(extracted_chunks)}") # Task 4 step 2: replace print with Log validation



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

# Row counts AFTER cleaning Task 2:      #step 2: Add row counts after cleaning
docs_after = len(legal_documents)
chunks_after = len(extracted_chunks)
logs_after = len(retrieval_logs)

# Task 4 Log the row count of each DataFrame immediately after cleaning
logging.info(f"Cleaned documents: {docs_before} → {docs_after} rows")
logging.info(f"Cleaned chunks: {chunks_before} → {chunks_after} rows")
logging.info(f"Cleaned retrieval logs: {logs_before} → {logs_after} rows")


#Task 2: Build data quality report - step 3: Add validation results to the report
quality_report = {
    "documents": {
        "before_cleaning": docs_before,
        "after_cleaning": docs_after,
        "rows_dropped": docs_before - docs_after,
        "validation": validate_documents(legal_documents)
    },
    "chunks": {
        "before_cleaning": chunks_before,
        "after_cleaning": chunks_after,
        "rows_dropped": chunks_before - chunks_after,
        "validation": validate_chunks(extracted_chunks)
    },
    "retrieval_logs": {
        "before_cleaning": logs_before,
        "after_cleaning": logs_after,
        "rows_dropped": logs_before - logs_after,
        "validation": retrieval_validation
    }
}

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
    'retrieval_logs'  #<- Task 1 step 4: Load cleaned retrieval logs
)

load_to_postgres(
    training_dataset,
    'training_dataset'
)

# Save the data quality report to a JSON file in the "reports" directory 
save_quality_report(
    quality_report,
    "reports/quality_report.json"
)

#print('Pipeline executed successfully.')
logging.info("Pipeline executed successfully.") # Task 4 step 2: replace print with Log success message
