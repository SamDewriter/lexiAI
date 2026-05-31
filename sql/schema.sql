CREATE TABLE legal_documents (
    document_id VARCHAR PRIMARY KEY,
    law_firm VARCHAR,
    document_title TEXT,
    document_type VARCHAR,
    upload_date TIMESTAMP,
    jurisdiction VARCHAR,
    file_size_mb NUMERIC,
    upload_channel VARCHAR
);


CREATE TABLE extracted_chunks (
    chunk_id VARCHAR PRIMARY KEY,
    document_id VARCHAR,
    chunk_text TEXT,
    page_number INTEGER,
    token_count INTEGER,
    extraction_confidence NUMERIC,
    chunk_word_count INTEGER
);


CREATE TABLE retrieval_logs (
    query_id VARCHAR PRIMARY KEY,
    user_question TEXT,
    retrieved_document_id VARCHAR,
    retrieval_score NUMERIC,
    user_feedback VARCHAR,
    response_time_ms INTEGER
);

-- Task 3: Step 1 Add a FOREIGN KEY constraint on extracted_chunks(document_id) referencing legal_documents(document_id)

ALTER TABLE extracted_chunks
ADD CONSTRAINT fk_chunks_document
FOREIGN KEY (document_id)
REFERENCES legal_documents(document_id);

--Task 3: Step 2 Add a FOREIGN KEY constraint on retrieval_logs(retrieved_document_id) referencing legal_documents(document_i
ALTER TABLE retrieval_logs
ADD CONSTRAINT fk_logs_document
FOREIGN KEY (retrieved_document_id)
REFERENCES legal_documents(document_id);


--Task 3: step 3 
--Add a CREATE TABLE training_dataset definition that matches the columns produced by build_training_dataset in transform.py- 
--Training dataset combines chunks with document metadata

CREATE TABLE training_dataset (
    chunk_id VARCHAR,
    document_id VARCHAR,
    chunk_text TEXT,
    token_count INTEGER,
    extraction_confidence NUMERIC,
    chunk_word_count INTEGER,
    document_title TEXT,
    document_type VARCHAR,
    jurisdiction VARCHAR,
    law_firm VARCHAR,
    upload_date TIMESTAMP,
    file_size_mb NUMERIC,
    FOREIGN KEY (document_id)
        REFERENCES legal_documents(document_id)
);