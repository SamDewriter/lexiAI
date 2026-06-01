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
    chunk_word_count INTEGER,
    FOREIGN KEY (document_id) REFERENCES legal_documents(document_id)
);


CREATE TABLE retrieval_logs (
    query_id VARCHAR PRIMARY KEY,
    user_question TEXT,
    retrieved_document_id VARCHAR,
    retrieval_score NUMERIC,
    user_feedback VARCHAR,
    response_time_ms INTEGER,
       FOREIGN KEY (retrieved_document_id) REFERENCES legal_documents(document_id)
);

CREATE TABLE training_dataset (
    chunk_id VARCHAR,
    document_id VARCHAR,
    chunk_text TEXT,
    page_number INTEGER,
    token_count INTEGER,
    extraction_confidence NUMERIC,
    chunk_word_count INTEGER,

    law_firm VARCHAR,
    document_title TEXT,
    document_type VARCHAR,
    upload_date TIMESTAMP,
    jurisdiction VARCHAR,
    file_size_mb NUMERIC,
    upload_channel VARCHAR
);
